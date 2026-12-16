<!-- source: DeepWiki mcp.deepwiki.com · repo viper-framework/viper · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [viper/common/objects.py](viper/common/objects.py)
- [viper/common/out.py](viper/common/out.py)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/database.py](viper/core/database.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/project.py](viper/core/project.py)
- [viper/core/session.py](viper/core/session.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/commands.py](viper/core/ui/commands.py)
- [viper/core/ui/console.py](viper/core/ui/console.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)

</details>



This document provides a detailed examination of Viper's core architectural components and their interactions. It covers the central execution engine, data models, plugin system, and storage mechanisms that form the foundation of the framework.

For information about specific user interfaces, see [User Interfaces](#4). For details on extending Viper with custom modules, see [Development Guide](#6).

## Architectural Overview

Viper's architecture is built around a central console engine that coordinates multiple subsystems through well-defined interfaces. The framework uses a layered approach where user interfaces, core services, and storage systems are clearly separated.

### Core System Components

```mermaid
graph TB
    subgraph "Execution Layer"
        Console["Console<br/>viper/core/ui/console.py"]
        Commands["Commands<br/>viper/core/ui/commands.py"]
    end
    
    subgraph "State Management"
        Sessions["__sessions__<br/>viper/core/session.py"]
        Projects["__project__<br/>viper/core/project.py"]
        Config["__config__<br/>viper/core/config.py"]
    end
    
    subgraph "Plugin System"
        PluginLoader["load_commands()<br/>load_modules()<br/>viper/core/plugins.py"]
        ModulesDict["__modules__<br/>viper/core/plugins.py"]
    end
    
    subgraph "Data Layer"
        Database["Database<br/>viper/core/database.py"]
        FileObject["File<br/>viper/common/objects.py"]
        MispEvent["MispEvent<br/>viper/common/objects.py"]
    end
    
    Console --> Commands
    Console --> Sessions
    Console --> Projects
    Console --> Config
    
    Commands --> PluginLoader
    PluginLoader --> ModulesDict
    
    Sessions --> FileObject
    Sessions --> MispEvent
    Sessions --> Database
    
    Projects --> Database
    Commands --> Database
```

**Sources:** [viper/core/ui/console.py](), [viper/core/ui/commands.py](), [viper/core/session.py](), [viper/core/project.py](), [viper/core/plugins.py](), [viper/core/database.py](), [viper/common/objects.py]()

## Central Execution Engine

The `Console` class serves as Viper's primary execution coordinator, handling command parsing, session management, and plugin orchestration.

### Console System Architecture

```mermaid
graph TD
    UserInput["User Input"] --> Parse["parse()<br/>viper/core/ui/console.py:76-89"]
    Parse --> Keywords["keywords()<br/>viper/core/ui/console.py:91-103"]
    Keywords --> CommandCheck{"Command Type?"}
    
    CommandCheck -->|"Built-in"| BuiltinExec["self.cmd.commands[root]['obj'](*args)<br/>viper/core/ui/console.py:315"]
    CommandCheck -->|"Module"| ModuleExec["module = __modules__[root]['obj']()<br/>viper/core/ui/console.py:320-322"]
    
    BuiltinExec --> SessionCheck["__sessions__.is_set()<br/>viper/core/ui/console.py:95"]
    ModuleExec --> StoreOutput["Database().add_analysis()<br/>viper/core/ui/console.py:326"]
    
    SessionCheck --> CurrentFile["__sessions__.current.file<br/>viper/core/ui/console.py:98"]
    SessionCheck --> MispEvent["__sessions__.current.misp_event<br/>viper/core/ui/console.py:233"]
```

The console implements a sophisticated command parsing system that supports:

- **Keyword Substitution**: The `$self` keyword is replaced with the current session file path [viper/core/ui/console.py:93-101]()
- **Command Chaining**: Multiple commands can be executed sequentially using semicolon separation [viper/core/ui/console.py:296-301]()
- **Output Redirection**: Commands can redirect output to files using the `>` operator [viper/core/ui/console.py:276-281]()

**Sources:** [viper/core/ui/console.py:69-339]()

### Command System

The `Commands` class manages the discovery and execution of built-in commands through the plugin system.

```mermaid
graph LR
    CommandsInit["Commands.__init__()<br/>viper/core/ui/commands.py:12-15"] --> LoadCommands["load_commands()<br/>viper/core/plugins.py:19-50"]
    LoadCommands --> ScanCmds["pkgutil.walk_packages(cmd.__path__)<br/>viper/core/plugins.py:26"]
    ScanCmds --> ImportCmd["importlib.import_module(cmd_name)<br/>viper/core/plugins.py:33"]
    ImportCmd --> InspectCmd["inspect.getmembers(cmd_module)<br/>viper/core/plugins.py:39"]
    InspectCmd --> CheckSubclass["issubclass(member_object, Command)<br/>viper/core/plugins.py:43"]
```

Commands are automatically discovered by scanning the [viper/core/ui/cmd/]() directory and registering classes that inherit from the `Command` abstract base class.

**Sources:** [viper/core/ui/commands.py:9-16](), [viper/core/plugins.py:19-50]()

## Core Data Models

### Session Management

The session system maintains the current analysis context through the `Sessions` and `Session` classes.

```mermaid
graph TB
    SessionsClass["Sessions<br/>viper/core/session.py:25-130"] --> CurrentSession["self.current<br/>Session object"]
    SessionsClass --> SessionsList["self.sessions<br/>List[Session]"]
    SessionsClass --> FindResults["self.find<br/>Database query results"]
    
    CurrentSession --> FileObj["Session.file<br/>File object"]
    CurrentSession --> MispObj["Session.misp_event<br/>MispEvent object"] 
    CurrentSession --> CreatedAt["Session.created_at<br/>datetime string"]
    CurrentSession --> SessionId["Session.id<br/>integer"]
    
    FileObj --> FilePath["File.path<br/>viper/common/objects.py:110"]
    FileObj --> FileHashes["File.md5, sha1, sha256, etc.<br/>viper/common/objects.py:115-120"]
    FileObj --> FileMetadata["File.size, type, mime<br/>viper/common/objects.py:112-114"]
```

Sessions provide context-aware operations:

- **File Sessions**: Created via `Sessions.new(path)` [viper/core/session.py:68-96]()
- **MISP Sessions**: Created via `Sessions.new(misp_event=event)` [viper/core/session.py:98-112]()
- **Session Validation**: Methods like `is_attached_file()` and `is_attached_misp()` ensure proper context [viper/core/session.py:32-52]()

**Sources:** [viper/core/session.py:13-130](), [viper/common/objects.py:107-237]()

### File Object Model

The `File` class provides comprehensive file analysis capabilities with automatic hash computation and metadata extraction.

| Property | Type | Description | Source |
|----------|------|-------------|---------|
| `path` | str | File system path | [viper/common/objects.py:110]() |
| `name` | str | Base filename | [viper/common/objects.py:126]() |
| `size` | int | File size in bytes | [viper/common/objects.py:127]() |
| `md5` | str | MD5 hash | [viper/common/objects.py:187]() |
| `sha256` | str | SHA256 hash | [viper/common/objects.py:189]() |
| `type` | str | File type description | [viper/common/objects.py:128]() |
| `mime` | str | MIME type | [viper/common/objects.py:129]() |
| `ssdeep` | str | Fuzzy hash | [viper/common/objects.py:131]() |

The File object automatically computes all hashes during initialization through the `get_hashes()` method [viper/common/objects.py:172-190]().

**Sources:** [viper/common/objects.py:107-237]()

## Plugin Architecture

Viper's extensibility is achieved through a dual plugin system that distinguishes between commands (system operations) and modules (analysis tools).

### Plugin Loading System

```mermaid
graph TD
    PluginInit["System Startup"] --> LoadCommands["load_commands()<br/>viper/core/plugins.py"]
    PluginInit --> LoadModules["load_modules()<br/>viper/core/plugins.py"]
    
    LoadCommands --> ScanCmdPath["pkgutil.walk_packages(cmd.__path__)<br/>viper/core/plugins.py:26"]
    LoadModules --> ScanModPath["pkgutil.walk_packages(modules.__path__)<br/>viper/core/plugins.py:64"]
    
    ScanCmdPath --> InspectCmd["inspect.getmembers(cmd_module)<br/>viper/core/plugins.py:39"]
    ScanModPath --> InspectMod["inspect.getmembers(module)<br/>viper/core/plugins.py:76"]
    
    InspectCmd --> RegisterCmd["plugins[member_object.cmd] = dict(...)<br/>viper/core/plugins.py:45-48"]
    InspectMod --> RegisterMod["plugins[member_object.cmd] = dict(...)<br/>viper/core/plugins.py:81-85"]
    
    RegisterCmd --> CommandsDict["Commands.commands<br/>viper/core/ui/commands.py:15"]
    RegisterMod --> ModulesDict["__modules__<br/>viper/core/plugins.py:90"]
```

The plugin system maintains two separate registries:

- **Commands Registry**: Built-in system commands loaded from [viper/core/ui/cmd/]() [viper/core/plugins.py:19-50]()
- **Modules Registry**: Analysis modules loaded from the configured module path [viper/core/plugins.py:53-87]()

Each plugin entry contains:
- `obj`: The class or instance to execute
- `description`: Help text
- `parser_args`: Command-line argument definitions
- `categories`: Module classification (modules only)

**Sources:** [viper/core/plugins.py:19-90](), [viper/core/ui/commands.py:12-15]()

## Project System

The project system provides workspace isolation through the `Project` class, enabling separate databases and storage for different analysis contexts.

### Project Structure

```mermaid
graph TB
    ProjectClass["Project<br/>viper/core/project.py:17-75"] --> BasePath["self.base_path<br/>~/.viper or cfg.paths.storage_path"]
    ProjectClass --> CurrentPath["self.path<br/>Current project directory"]
    ProjectClass --> ProjectName["self.name<br/>Project identifier"]
    
    BasePath --> DefaultProject["default/<br/>Base storage directory"]
    BasePath --> ProjectsDir["projects/<br/>viper/core/project.py:53"]
    
    ProjectsDir --> ProjectA["projects/malware_2023/"]
    ProjectsDir --> ProjectB["projects/apt_analysis/"]
    
    ProjectA --> ProjectADB["viper.db<br/>SQLite database"]
    ProjectA --> ProjectABin["binaries/<br/>File storage"]
    
    ProjectB --> ProjectBDB["viper.db<br/>SQLite database"]  
    ProjectB --> ProjectBBin["binaries/<br/>File storage"]
```

Projects provide complete data isolation:

- **Project Opening**: `__project__.open(name)` switches context [viper/core/project.py:46-58]()
- **Path Resolution**: `get_path()` returns current project directory [viper/core/project.py:66-70]()
- **Project Listing**: `get_project_list()` enumerates available projects [viper/core/project.py:79-94]()

**Sources:** [viper/core/project.py:17-94]()

## Database and Storage

### Database Schema

The database uses SQLAlchemy ORM with four main entities connected through association tables.

```mermaid
erDiagram
    Malware {
        int id PK
        string name
        int size
        string type
        string mime
        string md5
        string sha1
        string sha256
        string sha512
        string ssdeep
        datetime created_at
        int parent_id FK
    }
    
    Tag {
        int id PK
        string tag
    }
    
    Note {
        int id PK
        string title
        text body
    }
    
    Analysis {
        int id PK
        string cmd_line
        text results
        datetime stored_at
    }
    
    Malware ||--o{ Tag : "association_table"
    Malware ||--o{ Note : "association_table"
    Malware ||--o{ Analysis : "association_table"
    Malware ||--o{ Malware : "parent_id"
```

Key database operations:

- **File Storage**: `Database.add(obj)` stores File objects [viper/core/database.py:381-420]()
- **Search**: `Database.find(key, value)` performs queries [viper/core/database.py:531-589]()
- **Tag Management**: `add_tags()`, `delete_tag()` methods [viper/core/database.py:227-295]()
- **Analysis Storage**: `add_analysis()` stores module results [viper/core/database.py:661-677]()

**Sources:** [viper/core/database.py:43-701]()

### Database Connection Management

The `Database` class supports multiple database backends through SQLAlchemy:

```python
# Database engine selection logic
if connection.startswith("mysql+pymysql"):
    self.engine = create_engine(connection)
elif connection.startswith("postgresql"):
    self.engine = create_engine(connection, connect_args={"sslmode": "disable"})
else:
    # SQLite (default)
    db_path = os.path.join(__project__.get_path(), 'viper.db')
    self.engine = create_engine('sqlite:///{0}'.format(db_path), poolclass=NullPool)
```

Only SQLite supports the project system through `self.supports_projects = True` [viper/core/database.py:196, 223]().

**Sources:** [viper/core/database.py:194-226]()

## Configuration System

The `Config` class provides hierarchical configuration management with automatic file discovery and type coercion.

### Configuration File Resolution

```mermaid
graph TD
    ConfigInit["Config.__init__()<br/>viper/core/config.py:18-73"] --> CheckPaths["config_paths<br/>viper/core/config.py:24-30"]
    CheckPaths --> LocalConfig["./viper.conf"]
    CheckPaths --> UserConfig["~/.viper/viper.conf"]
    CheckPaths --> SystemConfig["/etc/viper/viper.conf"]
    
    LocalConfig -->|"exists"| UseLocal["self.config_file = config_path"]
    UserConfig -->|"exists"| UseUser["self.config_file = config_path"]
    SystemConfig -->|"exists"| UseSystem["self.config_file = config_path"]
    
    UseLocal --> ParseConfig["ConfigParser().read(self.config_file)<br/>viper/core/config.py:53-54"]
    UseUser --> ParseConfig
    UseSystem --> ParseConfig
    
    CheckPaths -->|"none exist"| CreateDefault["Create ~/.viper/viper.conf<br/>viper/core/config.py:41-50"]
    CreateDefault --> ParseConfig
```

Configuration sections are automatically converted to `Dictionary` objects with attribute access:

- **Section Access**: `__config__.database.connection` [viper/core/config.py:58-72]()
- **Type Coercion**: Automatic boolean and integer conversion [viper/core/config.py:61-72]()
- **HTTP Client**: Special parsing for proxy and TLS settings [viper/core/config.py:80-127]()

**Sources:** [viper/core/config.py:16-189]()

---

