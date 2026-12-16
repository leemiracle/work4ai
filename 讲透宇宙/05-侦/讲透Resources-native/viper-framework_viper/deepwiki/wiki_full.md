# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [setup.py](setup.py)
- [tests/core/test_config.py](tests/core/test_config.py)
- [tox.ini](tox.ini)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)

</details>



This document provides a comprehensive guide to installing, configuring, and taking your first steps with the Viper framework. It covers the essential setup procedures, initial configuration, and basic usage patterns needed to begin analyzing binary files and malware samples.

For detailed installation instructions and dependency management, see [Installation](#2.1). For comprehensive configuration options and customization, see [Configuration](#2.2).

## Installation Overview

Viper can be installed through multiple methods, with pip installation being the most straightforward approach for most users.

### Quick Installation

The simplest installation method uses pip:

```bash
pip3 install viper-framework
```

This installs the core framework with all essential dependencies defined in [setup.py:57-67]().

### Installation Flow

```mermaid
graph TD
    PIP["pip3 install viper-framework"] --> DEPS["Install Dependencies"]
    DEPS --> ENTRY["Create Console Entry Point"]
    ENTRY --> FIRST_RUN["First Run: viper"]
    
    DEPS --> PYTHON_MAGIC["python-magic==0.4.18"]
    DEPS --> REQUESTS["requests[socks]==2.24.0"]
    DEPS --> SQLALCHEMY["sqlalchemy==1.3.13"]
    DEPS --> OTHER_DEPS["terminaltables, pydeep, rarfile"]
    
    ENTRY --> MAIN_SCRIPT["viper.core.ui.main:main"]
    FIRST_RUN --> CONFIG_INIT["Config.__init__()"]
    CONFIG_INIT --> CONFIG_SEARCH["Search config paths"]
    CONFIG_SEARCH --> CREATE_SAMPLE["Create sample config"]
    CREATE_SAMPLE --> VIPER_DIR["~/.viper/viper.conf"]
```

**Installation and First Run Process**

Sources: [setup.py:49-53](), [setup.py:57-67](), [viper/core/config.py:16-51]()

## First Run Configuration

When Viper starts for the first time, it automatically handles initial configuration setup through the `Config` class.

### Configuration Discovery Process

```mermaid
graph TD
    START["viper command"] --> MAIN["main()"]
    MAIN --> CONFIG_INIT["Config.__init__()"]
    
    CONFIG_INIT --> SEARCH_PATHS["Search config_paths[]"]
    SEARCH_PATHS --> CWD["./viper.conf"]
    SEARCH_PATHS --> HOME["~/.viper/viper.conf"]  
    SEARCH_PATHS --> SYSTEM["/etc/viper/viper.conf"]
    
    CWD --> FOUND{"Config found?"}
    HOME --> FOUND
    SYSTEM --> FOUND
    
    FOUND -->|No| CREATE_LOCAL["Create ~/.viper/"]
    CREATE_LOCAL --> WRITE_SAMPLE["Write viper.conf.sample"]
    WRITE_SAMPLE --> PARSE_CONFIG["ConfigParser.read()"]
    
    FOUND -->|Yes| PARSE_CONFIG
    PARSE_CONFIG --> SET_ATTRIBUTES["setattr() for sections"]
    SET_ATTRIBUTES --> MODULE_PATH["Set default module_path"]
    MODULE_PATH --> CONSOLE["console.Console.start()"]
```

**Configuration Discovery and Initialization**

The configuration system searches for `viper.conf` in multiple locations with the following priority:
1. Current working directory: `./viper.conf`
2. User home directory: `~/.viper/viper.conf`
3. System directory: `/etc/viper/viper.conf`

If no configuration file exists, Viper creates the `~/.viper` directory and writes a default configuration from the embedded sample.

Sources: [viper/core/config.py:24-51](), [viper/core/ui/main.py:16-48]()

## Initial Setup Steps

### 1. Update Community Modules

After installation, update the community modules to access the full range of analysis capabilities:

```bash
viper
> update-modules
```

The `update-modules` command clones or updates the community module repository:

```mermaid
graph TD
    CMD["update-modules command"] --> UPDATE_CLASS["UpdateModules.run()"]
    UPDATE_CLASS --> MODULE_PATH["cfg.paths.module_path"]
    MODULE_PATH --> CHECK_EXISTS{"modules/ exists?"}
    
    CHECK_EXISTS -->|Yes| GIT_PULL["git pull"]
    CHECK_EXISTS -->|No| GIT_CLONE["git clone viper-modules.git"] 
    
    GIT_PULL --> SUBMODULE_INIT["git submodule init"]
    GIT_CLONE --> SUBMODULE_INIT
    SUBMODULE_INIT --> SUBMODULE_UPDATE["git submodule update"]
    SUBMODULE_UPDATE --> PIP_INSTALL["pip3 install -r requirements.txt"]
    PIP_INSTALL --> RESTART["Restart viper"]
```

**Module Update Process**

The `UpdateModules` command handles downloading and installing community-contributed analysis modules from the GitHub repository at `https://github.com/viper-framework/viper-modules`.

Sources: [viper/core/ui/cmd/update-modules.py:15-60]()

### 2. Verify Installation

Use the `about` command to verify your installation and view system information:

```bash
> about
```

This displays:
- Viper version and Python version
- Configuration file location  
- Active project and storage paths
- Module path and database location

Sources: [viper/core/ui/cmd/about.py:15-54]()

## Basic Usage Workflow

### Console Interface Overview

Viper's primary interface is the interactive console, which provides access to both built-in commands and analysis modules.

```mermaid
graph TD
    CONSOLE_START["Console.start()"] --> COMMAND_INPUT["User Input"]
    COMMAND_INPUT --> PARSE["Command Parsing"]
    
    PARSE --> BUILTIN{"Built-in Command?"}
    PARSE --> MODULE{"Analysis Module?"}
    
    BUILTIN -->|Yes| LOAD_COMMANDS["load_commands()"]
    MODULE -->|Yes| LOAD_MODULES["load_modules()"]
    
    LOAD_COMMANDS --> CMD_CLASSES["Command Classes"]
    LOAD_MODULES --> MODULE_CLASSES["Module Classes"]
    
    CMD_CLASSES --> HELP_CMD["Help.run()"]
    CMD_CLASSES --> OPEN_CMD["Open.run()"]
    CMD_CLASSES --> STORE_CMD["Store.run()"]
    
    MODULE_CLASSES --> LIEF_MOD["modules.lief"]
    MODULE_CLASSES --> PE_MOD["modules.pe"]
    MODULE_CLASSES --> OFFICE_MOD["modules.office"]
```

**Command and Module Loading System**

The console system dynamically loads commands from `viper.core.ui.cmd` and modules from the configured `module_path`.

Sources: [viper/core/plugins.py:19-91](), [viper/core/ui/cmd/help.py:9-47]()

### Essential Commands

| Command | Purpose | Class |
|---------|---------|-------|
| `help` | List available commands and modules | `Help` |
| `about` | Show system information | `About` |
| `update-modules` | Download community modules | `UpdateModules` |
| `open` | Load a file for analysis | `Open` |
| `projects` | Manage project workspaces | `Projects` |

### First Analysis Session

1. **Start Viper**: Run `viper` from command line
2. **Create/Open Project**: Use project isolation for different analysis tasks
3. **Open Sample**: Load a binary file using `open /path/to/file`
4. **Run Analysis**: Execute modules like `pe`, `lief`, or `yarascan`
5. **Store Results**: Save analysis results and metadata

## Configuration Essentials

The default configuration provides sensible defaults for most use cases. Key configuration sections include:

- **paths**: Storage and module locations
- **database**: Database connection settings
- **modules**: Module behavior configuration
- **http_client**: Proxy and TLS settings for external connections

The configuration uses Python's `ConfigParser` with automatic type detection for boolean and integer values.

Sources: [viper/core/config.py:52-79]()

## Next Steps

After completing the initial setup:

1. Explore the available analysis modules using `help`
2. Create dedicated projects for different analysis tasks
3. Import sample files and begin analysis
4. Customize configuration for your specific environment

For detailed command usage, see [Command Line Interface](#4.1). For information about analysis capabilities, see [Analysis Modules](#5).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [setup.py](setup.py)
- [tox.ini](tox.ini)
- [viper/common/autorun.py](viper/common/autorun.py)
- [viper/core/storage.py](viper/core/storage.py)

</details>



This document covers the installation process for the Viper framework, including system requirements, dependency management, and post-installation setup. For information about configuring Viper after installation, see [Configuration](#2.2). For development setup instructions, see [Development Setup](#6.1).

## Overview

Viper can be installed through multiple methods depending on your use case. The framework requires Python 3.4+ and several system-level dependencies for full functionality. Installation involves setting up the core framework, installing analysis modules, and configuring the runtime environment.

## Installation Flow

```mermaid
flowchart TD
    START["Installation Start"] --> CHECK_PYTHON["Check Python 3.4+ Available"]
    CHECK_PYTHON --> INSTALL_SYSTEM["Install System Dependencies"]
    INSTALL_SYSTEM --> CHOOSE_METHOD{"Choose Installation Method"}
    
    CHOOSE_METHOD -->|Production Use| PIP_INSTALL["pip install viper-framework"]
    CHOOSE_METHOD -->|Development| SOURCE_INSTALL["Clone Repository & pip install -e ."]
    CHOOSE_METHOD -->|Containerized| DOCKER_INSTALL["Docker Deployment"]
    
    PIP_INSTALL --> POST_INSTALL["Post-Installation Setup"]
    SOURCE_INSTALL --> POST_INSTALL
    DOCKER_INSTALL --> POST_INSTALL
    
    POST_INSTALL --> UPDATE_MODULES["Run: echo 'update-modules' | viper"]
    UPDATE_MODULES --> CREATE_CONFIG["Create ~/.viper/ Directory Structure"]
    CREATE_CONFIG --> VERIFY["Verify Installation: echo 'exit' | viper"]
    VERIFY --> COMPLETE["Installation Complete"]
```

Sources: [setup.py:40-86](), [.travis.yml:18-36](), [tox.ini:29-37]()

## System Requirements

### Python Version Support

Viper supports Python 3.4 through 3.8, with active testing on versions 3.6, 3.7, and 3.8. The framework is distributed as a Python package and requires pip for installation.

| Python Version | Support Status |
|----------------|----------------|
| 3.4, 3.5       | Supported      |
| 3.6, 3.7, 3.8  | Actively Tested |

### System Dependencies

The following system packages are required for full functionality:

| Package      | Purpose                    | Required For        |
|--------------|----------------------------|---------------------|
| `gcc`        | Compiling native modules   | Core functionality  |
| `libssl-dev` | SSL/TLS support            | Network operations  |
| `swig`       | Native bindings            | Module compilation  |
| `ssdeep`     | Fuzzy hashing              | File analysis       |
| `libfuzzy-dev` | Fuzzy hash development libs | ssdeep support    |
| `p7zip-full` | Archive extraction         | File processing     |
| `unrar`      | RAR archive support        | Archive analysis    |
| `tor`        | Anonymous networking       | Network modules     |
| `clamav-daemon` | Antivirus scanning      | Malware detection   |

#### Ubuntu/Debian Installation
```bash
sudo apt-get update
sudo apt-get install gcc python-socks libssl-dev swig p7zip-full unrar ssdeep libfuzzy-dev tor clamav-daemon
```

Sources: [.travis.yml:19-23]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

Install the latest stable release from PyPI:

```bash
pip3 install viper-framework
```

This method installs the `viper-framework` package with all Python dependencies automatically resolved. The installation creates a console script entry point at `viper.core.ui.main:main`.

### Method 2: Source Installation

For development or to use the latest features:

```bash
git clone https://github.com/viper-framework/viper.git
cd viper
pip3 install -e .
```

The `-e` flag installs in development mode, allowing code changes to take effect immediately.

### Method 3: Docker Deployment

Docker installation provides an isolated environment with all dependencies pre-configured. Refer to the project's Docker documentation for container-specific setup instructions.

Sources: [setup.py:49-53](), [.travis.yml:25-28]()

## Python Dependencies

The following Python packages are automatically installed as dependencies:

```mermaid
graph TD
    VIPER["viper-framework"] --> MAGIC["python-magic==0.4.18"]
    VIPER --> REQUESTS["requests[socks]==2.24.0"]  
    VIPER --> CACHE["requests-cache==0.5.2"]
    VIPER --> SCANDIR["scandir==1.10"]
    VIPER --> SIX["six==1.15.0"]
    VIPER --> SQLALCHEMY["sqlalchemy==1.3.13"]
    VIPER --> TABLES["terminaltables==3.1.0"]
    VIPER --> PYDEEP["pydeep==0.4"]
    VIPER --> RARFILE["rarfile==3.1"]
    
    MAGIC --> FILE_TYPE["File type detection"]
    REQUESTS --> HTTP_OPS["HTTP operations with proxy support"]
    CACHE --> REQUEST_CACHE["HTTP request caching"]
    SQLALCHEMY --> DATABASE["Database operations"]
    TABLES --> CLI_OUTPUT["Command-line table formatting"]
    PYDEEP --> FUZZY_HASH["Fuzzy hashing support"]
    RARFILE --> RAR_SUPPORT["RAR archive handling"]
```

Sources: [setup.py:57-67]()

## Post-Installation Setup

### Module Update

After installation, initialize the module system:

```bash
echo "update-modules" | viper
```

This command updates the internal module registry and ensures all analysis modules are properly loaded.

### Directory Structure Creation

Viper automatically creates its directory structure on first run:

```mermaid
graph TD
    HOME["~/.viper/"] --> PROJECTS["projects/"]
    HOME --> MODULES["modules/"]
    HOME --> CONFIG["viper.conf"]
    HOME --> YARA["yara/"]
    
    PROJECTS --> DEFAULT_PROJECT["default/"]
    DEFAULT_PROJECT --> BINARIES["binaries/"]
    DEFAULT_PROJECT --> VIPER_DB["viper.db"]
    
    BINARIES --> HASH_DIRS["SHA256-based subdirectories"]
    HASH_DIRS --> SAMPLE_FILES["Binary samples"]
    
    MODULES --> EXTERNAL_MODULES["User-installed modules"]
    YARA --> YARA_RULES["YARA rule files"]
```

Sources: [viper/core/storage.py:18-30](), [MANIFEST.in:7-8]()

### Configuration Files

The installation includes sample configuration files:

| File | Purpose | Location |
|------|---------|----------|
| `viper.conf.sample` | Main configuration template | Package data |
| `settings_local.py.sample` | Web interface settings | Package data |

These are copied to the user directory structure during first run and can be customized as needed.

## Installation Verification

### Basic Functionality Test

Verify the installation by running:

```bash
echo "exit" | viper
```

This should start Viper, load all modules, and exit cleanly without errors.

### Module Loading Test

Check that modules are properly loaded:

```bash
viper
help modules
exit
```

This displays all available analysis modules and confirms the plugin system is working correctly.

### Service Dependencies Test

For systems with ClamAV integration, verify the daemon is running:

```bash
sudo service clamav-daemon status
sudo service clamav-freshclam status
```

Sources: [.travis.yml:29-35](), [tox.ini:33-35]()

## Build and Distribution

The framework uses a standard Python setuptools configuration for packaging and distribution:

```mermaid
graph LR
    SOURCE["Source Code"] --> SETUP["setup.py"]
    SETUP --> BUILD["python3 setup.py sdist bdist_wheel"]
    BUILD --> DIST["dist/ directory"]
    DIST --> UPLOAD["twine upload"]
    UPLOAD --> PYPI["PyPI Repository"]
    
    SETUP --> ENTRY_POINTS["Console Scripts"]
    SETUP --> PACKAGE_DATA["Configuration Files"]
    SETUP --> DEPENDENCIES["Python Dependencies"]
```

The build process packages Python code, configuration templates, and data files into distributable wheels and source distributions.

Sources: [setup.py:14-86](), [Makefile:6-13](), [MANIFEST.in:1-13]()

## Troubleshooting Common Issues

### Missing System Dependencies

If modules fail to load, ensure all system dependencies are installed. The most common issues involve missing development headers for SSL or fuzzy hashing libraries.

### Permission Issues

Viper creates directories in the user's home directory. Ensure the installation user has write permissions to `~/.viper/`.

### Module Update Failures

If `update-modules` fails, check that git is available and network access allows fetching module updates from external repositories.

Sources: [.travis.yml:18-31](), [viper/common/autorun.py:29-66]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/core/test_config.py](tests/core/test_config.py)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)

</details>



This document explains Viper's configuration system, including configuration file resolution, structure, and how configuration data is accessed throughout the framework. The configuration system manages all runtime settings for Viper, from database connections to module paths and HTTP client settings.

For information about project-specific configuration and isolation, see [Project System](#3.4). For details about module loading and plugin configuration, see [Plugin Architecture](#3.5).

## Configuration File Resolution

Viper uses a hierarchical approach to locate its configuration file, checking multiple paths in order of priority:

```mermaid
flowchart TD
    Start["System Startup"] --> CheckCLI["Check CLI parameter cfg"]
    CheckCLI -->|cfg provided| ValidateCLI{"File exists?"}
    CheckCLI -->|no cfg| CheckCWD["Check ./viper.conf"]
    
    ValidateCLI -->|yes| UseCLI["Use provided config"]
    ValidateCLI -->|no| CheckCWD
    
    CheckCWD -->|exists| UseCWD["Use ./viper.conf"]
    CheckCWD -->|not exists| CheckHome["Check ~/.viper/viper.conf"]
    
    CheckHome -->|exists| UseHome["Use ~/.viper/viper.conf"]
    CheckHome -->|not exists| CheckSystem["Check /etc/viper/viper.conf"]
    
    CheckSystem -->|exists| UseSystem["Use /etc/viper/viper.conf"]
    CheckSystem -->|not exists| CreateDefault["Create ~/.viper/viper.conf from sample"]
    
    UseCLI --> ParseConfig["Parse configuration file"]
    UseCWD --> ParseConfig
    UseHome --> ParseConfig
    UseSystem --> ParseConfig
    CreateDefault --> ParseConfig
```

The `Config` class implements this resolution logic in its constructor, prioritizing local configurations over global ones to allow per-project customization.

**Sources:** [viper/core/config.py:18-51]()

## Configuration Class Architecture

The configuration system centers around the `Config` class, which handles file parsing and provides attribute-based access to configuration sections:

```mermaid
classDiagram
    class Config {
        +config_file: str
        +_config: ConfigParser
        +__init__(cfg=None)
        +parse_http_client(section=None)
        +get(section)
        +__getattr__(attr)
    }
    
    class ConfigParser {
        +read(filename)
        +sections()
        +items(section)
        +getboolean(section, name)
        +getint(section, name)
        +get(section, name)
    }
    
    class Dictionary {
        +dynamic attributes
    }
    
    Config --> ConfigParser : uses
    Config --> Dictionary : creates sections as
    
    note for Config "Global instance: __config__"
    note for Dictionary "Each config section becomes a Dictionary object"
```

The `Config` class automatically converts configuration sections into `Dictionary` objects, allowing dot-notation access to configuration values throughout the codebase.

**Sources:** [viper/core/config.py:16-186]()

## Configuration Data Flow

Configuration data flows through the system via the global `__config__` instance, which is imported and used by various subsystems:

```mermaid
flowchart TB
    subgraph "Configuration Loading"
        ConfigFile["viper.conf"]
        ConfigParser["ConfigParser"]
        ConfigClass["Config class"]
        GlobalInstance["__config__ global instance"]
    end
    
    subgraph "Configuration Consumers"
        PluginLoader["load_modules()"]
        HTTPClient["HTTP client configuration"]
        ModulePath["Module path resolution"]
        DatabaseConfig["Database configuration"]
        ProjectSystem["Project system"]
    end
    
    ConfigFile --> ConfigParser
    ConfigParser --> ConfigClass
    ConfigClass --> GlobalInstance
    
    GlobalInstance --> PluginLoader
    GlobalInstance --> HTTPClient
    GlobalInstance --> ModulePath
    GlobalInstance --> DatabaseConfig
    GlobalInstance --> ProjectSystem
    
    PluginLoader --> ModuleDiscovery["sys.path.insert(0, cfg.paths.module_path)"]
    HTTPClient --> ProxySettings["proxies, verify, cert attributes"]
```

The configuration system supports automatic type conversion, parsing boolean and integer values from string configuration entries.

**Sources:** [viper/core/config.py:52-73](), [viper/core/plugins.py:54-55]()

## HTTP Client Configuration

Viper includes specialized HTTP client configuration handling through the `parse_http_client()` method, supporting proxy settings, TLS verification, and client certificates:

| Configuration Option | Purpose | Default |
|---------------------|---------|---------|
| `https_proxy` | HTTP/HTTPS proxy URL | None (uses environment) |
| `no_proxy` | Bypass proxy for these hosts | None |
| `tls_verify` | Enable TLS certificate verification | True |
| `tls_ca_bundle` | Custom CA bundle path | None |
| `tls_client_cert` | Client certificate for authentication | None |

The HTTP configuration system supports both global settings in the `[http_client]` section and per-module overrides, allowing modules to customize their HTTP behavior while inheriting sensible defaults.

```mermaid
flowchart LR
    GlobalHTTP["[http_client] section"] --> DefaultSettings["Default HTTP settings"]
    ModuleSection["[module_name] section"] --> ModuleSettings["Module-specific overrides"]
    
    DefaultSettings --> MergedConfig["Merged configuration"]
    ModuleSettings --> MergedConfig
    
    MergedConfig --> ProxyConfig["proxies attribute"]
    MergedConfig --> VerifyConfig["verify attribute"]
    MergedConfig --> CertConfig["cert attribute"]
```

**Sources:** [viper/core/config.py:80-168](), [tests/core/test_config.py:52-142]()

## Module Path Configuration

The configuration system manages module discovery paths, automatically setting up the module search path if not explicitly configured:

```mermaid
flowchart TD
    CheckModulePath{"module_path configured?"}
    CheckModulePath -->|yes| UseConfigured["Use configured path"]
    CheckModulePath -->|no| SetDefault["Set to ~/.viper"]
    
    SetDefault --> CreateDir{"Directory exists?"}
    CreateDir -->|no| MakeDir["os.makedirs()"]
    CreateDir -->|yes| PathReady["Module path ready"]
    MakeDir --> PathReady
    UseConfigured --> PathReady
    
    PathReady --> PluginLoader["load_modules() adds to sys.path"]
    PluginLoader --> ModuleDiscovery["pkgutil.walk_packages()"]
```

The module path configuration integrates with the plugin loading system, ensuring that custom modules can be discovered and loaded from the configured location.

**Sources:** [viper/core/config.py:74-78](), [viper/core/plugins.py:54-55]()

## Configuration Access Patterns

Components throughout Viper access configuration using consistent patterns:

```python
# Import the global configuration instance
from viper.core.config import __config__
cfg = __config__

# Access configuration sections and values
database_path = cfg.database.connection
module_path = cfg.paths.module_path
store_output = cfg.modules.store_output

# Handle missing sections gracefully
http_settings = cfg.get("http_client")  # Returns None if missing
```

The configuration system includes error handling for missing sections, returning `None` and logging warnings when requested sections don't exist, preventing crashes due to incomplete configuration files.

**Sources:** [viper/core/config.py:170-183](), [viper/core/ui/cmd/update-modules.py:12-26]()

## Configuration Testing

The configuration system includes comprehensive tests covering file resolution, section parsing, HTTP client configuration, and error handling scenarios:

| Test Category | Coverage |
|---------------|----------|
| Basic initialization | Config class instantiation and file resolution |
| Section parsing | Boolean, integer, and string value parsing |
| HTTP client configuration | Global and per-module HTTP settings |
| Missing sections | Graceful handling of undefined configuration sections |
| Type conversion | Automatic conversion of configuration values |

**Sources:** [tests/core/test_config.py:10-142]()

---

# Page: Core Architecture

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

# Page: UI and Command System

# UI and Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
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



This document covers Viper's user interface and command processing system, focusing on the console interface, command parsing, and built-in command architecture. The command system provides the primary means for users to interact with Viper's core functionality including file management, project operations, and session control.

For information about analysis modules and extensibility, see [Plugin Architecture](#3.5). For details about the web interface, see [Web Interface](#4.2).

## Console Interface Architecture

The console interface serves as the primary entry point for CLI-based interaction with Viper. The `Console` class manages the main interactive loop, handles user input processing, and coordinates command execution.

### Console System Components

```mermaid
graph TB
    subgraph "Console Interface"
        Console["Console"]
        Commands["Commands"]
        CommandLoader["load_commands()"]
    end
    
    subgraph "Input Processing"
        Parse["parse()"]
        Keywords["keywords()"]
        Completion["Auto-completion"]
    end
    
    subgraph "Built-in Commands"
        HelpCmd["/cmd/help.py"]
        OpenCmd["/cmd/open.py"] 
        StoreCmd["/cmd/store.py"]
        FindCmd["/cmd/find.py"]
        NotesCmd["/cmd/notes.py"]
        AnalysisCmd["/cmd/analysis.py"]
        ProjectsCmd["/cmd/projects.py"]
    end
    
    subgraph "Core Integration"
        Sessions["__sessions__"]
        Projects["__project__"]
        Database["Database"]
        Modules["__modules__"]
    end
    
    Console --> Parse
    Console --> Keywords
    Console --> Completion
    Console --> Commands
    
    Commands --> CommandLoader
    CommandLoader --> HelpCmd
    CommandLoader --> OpenCmd
    CommandLoader --> StoreCmd
    CommandLoader --> FindCmd
    CommandLoader --> NotesCmd
    CommandLoader --> AnalysisCmd
    CommandLoader --> ProjectsCmd
    
    Console --> Sessions
    Console --> Projects
    Console --> Database
    Console --> Modules
```

Sources: [viper/core/ui/console.py:1-339](), [viper/core/ui/commands.py:1-16]()

## Command Processing Flow

The console processes user input through a structured pipeline that handles parsing, keyword substitution, command routing, and execution coordination.

### Input Processing Pipeline

```mermaid
graph TD
    UserInput["User Input"] --> CheckSpecial{"Special Command?"}
    
    CheckSpecial -->|"!"| SystemCmd["os.system()"]
    CheckSpecial -->|"exit/quit"| StopConsole["self.stop()"]
    CheckSpecial -->|Normal| ProcessInput["Process Input"]
    
    ProcessInput --> KeywordSub["keywords()"]
    KeywordSub --> OutputRedirect{"Contains '>'?"}
    
    OutputRedirect -->|Yes| SetOutput["Set console_output filename"]
    OutputRedirect -->|No| CommandSplit["Split by ';'"]
    SetOutput --> CommandSplit
    
    CommandSplit --> ParseCmd["parse()"]
    ParseCmd --> CommandType{"Command Type?"}
    
    CommandType -->|"Built-in"| ExecCommand["self.cmd.commands[root]['obj'](*args)"]
    CommandType -->|"Module"| ExecModule["module = __modules__[root]['obj']()"]
    CommandType -->|"Unknown"| ErrorMsg["Command not recognized"]
    
    ExecCommand --> StoreAnalysis{"Store Output?"}
    ExecModule --> ModuleRun["module.run()"]
    ModuleRun --> StoreAnalysis
    
    StoreAnalysis -->|"Yes"| DatabaseStore["Database().add_analysis()"]
    StoreAnalysis -->|"No"| NextCommand["Next Command"]
    DatabaseStore --> NextCommand
    
    NextCommand --> MoreCommands{"More Commands?"}
    MoreCommands -->|Yes| CommandSplit
    MoreCommands -->|No| ResetOutput["Reset console_output"]
```

Sources: [viper/core/ui/console.py:214-339](), [viper/core/ui/console.py:76-89](), [viper/core/ui/console.py:91-103]()

## Built-in Commands Architecture

Built-in commands provide core functionality for repository management, session control, and system operations. Each command is implemented as a separate class inheriting from the `Command` abstract base class.

### Command Class Structure

```mermaid
graph TB
    subgraph "Command Base Class"
        AbstractCommand["Command (Abstract)"]
        CommandInterface["cmd, description, run()"]
        ParserSetup["ArgumentParser setup"]
    end
    
    subgraph "File Management Commands"
        OpenCommand["Open"]
        StoreCommand["Store"] 
        FindCommand["Find"]
        DeleteCommand["Delete"]
        InfoCommand["Info"]
    end
    
    subgraph "Session Commands"
        SessionsCommand["Sessions"]
        CloseCommand["Close"]
    end
    
    subgraph "Project Commands"
        ProjectsCommand["Projects"]
        CopyCommand["Copy"]
    end
    
    subgraph "Analysis Commands"
        NotesCommand["Notes"]
        AnalysisCommand["Analysis"]
        TagsCommand["Tags"]
    end
    
    subgraph "System Commands"
        HelpCommand["Help"]
        AboutCommand["About"]
        ClearCommand["Clear"]
    end
    
    AbstractCommand --> OpenCommand
    AbstractCommand --> StoreCommand
    AbstractCommand --> FindCommand
    AbstractCommand --> DeleteCommand
    AbstractCommand --> InfoCommand
    AbstractCommand --> SessionsCommand
    AbstractCommand --> CloseCommand
    AbstractCommand --> ProjectsCommand
    AbstractCommand --> CopyCommand
    AbstractCommand --> NotesCommand
    AbstractCommand --> AnalysisCommand
    AbstractCommand --> TagsCommand
    AbstractCommand --> HelpCommand
    AbstractCommand --> AboutCommand
    AbstractCommand --> ClearCommand
```

Sources: [viper/core/ui/cmd/analysis.py:13-77](), [viper/core/ui/cmd/notes.py:14-119]()

## Command vs Module System

Viper distinguishes between built-in commands and analysis modules, with different loading mechanisms and execution patterns.

### Command and Module Loading

```mermaid
graph LR
    subgraph "System Startup"
        ConsoleInit["Console.__init__()"]
        CommandsInit["Commands.__init__()"]
    end
    
    subgraph "Command Loading"
        LoadCommands["load_commands()"]
        ScanCmdDir["Scan viper/core/ui/cmd/"]
        CommandMap["self.commands mapping"]
    end
    
    subgraph "Module Loading"
        LoadModules["load_modules()"]
        ScanModDir["Scan modules/ directory"]
        ModuleMap["__modules__ mapping"]
    end
    
    subgraph "Execution Context"
        BuiltinExec["command_obj(*args)"]
        ModuleExec["module.set_commandline(args); module.run()"]
    end
    
    ConsoleInit --> CommandsInit
    CommandsInit --> LoadCommands
    LoadCommands --> ScanCmdDir
    ScanCmdDir --> CommandMap
    
    ConsoleInit --> LoadModules
    LoadModules --> ScanModDir
    ScanModDir --> ModuleMap
    
    CommandMap --> BuiltinExec
    ModuleMap --> ModuleExec
```

Sources: [viper/core/ui/commands.py:9-16](), [viper/core/ui/console.py:314-329]()

## User Input Features

The console interface provides several advanced input processing features including auto-completion, keyword substitution, and output redirection.

### Auto-completion System

| Feature | Implementation | Scope |
|---------|---------------|--------|
| Command completion | `complete()` function | All built-in commands and modules |
| Argument completion | Parser args lookup | Command-specific options |
| File path completion | `glob.glob()` | Commands with `fs_path_completion` flag |
| Project completion | `get_project_list()` | `projects --switch` and `copy` commands |
| Module completion | `__modules__` lookup | Module names and subparser args |

### Input Processing Features

| Feature | Syntax | Implementation |
|---------|--------|---------------|
| Keyword substitution | `$self` | Replaced with current session file path |
| Output redirection | `command > file` | Sets `console_output["filename"]` |
| Command chaining | `cmd1; cmd2; cmd3` | Split by `;` and execute sequentially |
| System commands | `!command` | Direct `os.system()` execution |
| History | Auto-saved | Per-project `.viperhistory` file |

Sources: [viper/core/ui/console.py:117-189](), [viper/core/ui/console.py:91-103](), [viper/core/ui/console.py:274-288]()

## Core System Integration

Commands integrate with Viper's core systems through well-defined interfaces, enabling operations on sessions, projects, and the database.

### Integration Points

```mermaid
graph TB
    subgraph "Command Layer"
        CommandExec["Command Execution"]
        SessionCheck["__sessions__.is_set()"]
        DatabaseOps["Database operations"]
        ProjectOps["Project operations"]
    end
    
    subgraph "Session System"
        CurrentSession["__sessions__.current"]
        FileObject["File object"]
        MispEvent["MISP event object"]
    end
    
    subgraph "Database Layer"
        DatabaseFind["db.find()"]
        DatabaseAdd["db.add()"]
        DatabaseUpdate["db.edit_note()"]
        DatabaseDelete["db.delete()"]
    end
    
    subgraph "Project System"
        ProjectSwitch["__project__.open()"]
        ProjectPath["__project__.get_path()"]
        ProjectList["get_project_list()"]
    end
    
    CommandExec --> SessionCheck
    SessionCheck --> CurrentSession
    CurrentSession --> FileObject
    CurrentSession --> MispEvent
    
    CommandExec --> DatabaseOps
    DatabaseOps --> DatabaseFind
    DatabaseOps --> DatabaseAdd
    DatabaseOps --> DatabaseUpdate
    DatabaseOps --> DatabaseDelete
    
    CommandExec --> ProjectOps
    ProjectOps --> ProjectSwitch
    ProjectOps --> ProjectPath
    ProjectOps --> ProjectList
```

### Command State Dependencies

| Command Category | Session Required | Database Required | File Required |
|-----------------|------------------|-------------------|---------------|
| File operations (`open`, `info`, `export`) | Yes | Optional | Yes |
| Search operations (`find`) | No | Yes | No |
| Session management (`sessions`, `close`) | Optional | No | No |
| Project management (`projects`) | No | Optional | No |
| Analysis operations (`notes`, `analysis`) | Yes | Yes | Yes |
| System operations (`help`, `about`) | No | No | No |

Sources: [viper/core/ui/cmd/analysis.py:36-46](), [viper/core/ui/cmd/notes.py:40-44](), [viper/core/ui/console.py:224-244]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [viper/common/objects.py](viper/common/objects.py)
- [viper/common/out.py](viper/common/out.py)
- [viper/core/database.py](viper/core/database.py)
- [viper/core/project.py](viper/core/project.py)
- [viper/core/session.py](viper/core/session.py)
- [viper/core/ui/commands.py](viper/core/ui/commands.py)
- [viper/core/ui/console.py](viper/core/ui/console.py)

</details>



Session management is the core state management system in Viper that tracks the current analysis context for users. Sessions maintain references to files being analyzed, MISP events being worked with, and provide the context that commands and modules operate within. This system enables users to work with multiple files and analysis contexts while maintaining state across command invocations.

For information about the project system that provides workspace isolation, see [Project System](#3.4). For details about the console interface that displays session information, see [UI and Command System](#3.1).

## Core Session Architecture

The session management system is built around two primary classes: `Session` for individual session instances and `Sessions` for managing the collection of active sessions.

```mermaid
classDiagram
    class Sessions {
        +Session current
        +list sessions
        +object find
        +bool is_set()
        +bool is_attached_file(quiet)
        +bool is_attached_misp(quiet)
        +void new(path, misp_event)
        +void switch(session)
        +void close()
    }
    
    class Session {
        +int id
        +File file
        +datetime created_at
        +MispEvent misp_event
    }
    
    class File {
        +str path
        +str name
        +int size
        +str sha256
        +str md5
        +str tags
        +bytes data
    }
    
    class MispEvent {
        +MISPEvent event
        +bool off
        +str current_dump_file
        +void online()
        +void offline()
    }
    
    Sessions "1" --> "*" Session : "manages"
    Sessions "1" --> "1" Session : "current"
    Session "1" --> "0..1" File : "file"
    Session "1" --> "0..1" MispEvent : "misp_event"
```

**Sources:** [viper/core/session.py:13-23](), [viper/core/session.py:25-31](), [viper/common/objects.py:107-124](), [viper/common/objects.py:43-58]()

## Session Objects and Data Types

Sessions can contain two primary types of analysis objects: files for binary analysis and MISP events for threat intelligence workflows.

### File Objects

File objects encapsulate all metadata and properties of files being analyzed. They are automatically populated with cryptographic hashes, file type information, and database references when created.

| Property | Type | Description |
|----------|------|-------------|
| `path` | str | Filesystem path to the file |
| `name` | str | Base filename |
| `size` | int | File size in bytes |
| `sha256`, `md5`, `sha1` | str | Cryptographic hashes |
| `type`, `mime` | str | File type identification |
| `ssdeep` | str | Fuzzy hash for similarity matching |
| `id` | int | Database record ID if stored |
| `tags` | str | Comma-separated tag list |

**Sources:** [viper/common/objects.py:107-132](), [viper/core/session.py:82-95]()

### MISP Event Objects

MISP event objects wrap PyMISP event structures and provide additional Viper-specific functionality for working with threat intelligence data.

```mermaid
graph TB
    subgraph "MISP Integration"
        ME["MispEvent"] --> PE["PyMISP.MISPEvent"]
        ME --> OF["off: bool"]
        ME --> DF["current_dump_file: str"]
    end
    
    subgraph "Event Data Access"
        PE --> IPS["get_all_ips()"]
        PE --> DOMAINS["get_all_domains()"]  
        PE --> URLS["get_all_urls()"]
        PE --> HASHES["get_all_hashes()"]
    end
    
    subgraph "State Management"
        OF --> ONLINE["online()"]
        OF --> OFFLINE["offline()"]
    end
```

**Sources:** [viper/common/objects.py:43-88]()

## Session Lifecycle Management

The session lifecycle is managed through the `Sessions` class, which maintains both individual session instances and the global current session state.

```mermaid
stateDiagram-v2
    [*] --> NoSession : "System Start"
    
    NoSession --> FileSession : "new(path=file_path)"
    NoSession --> MispSession : "new(misp_event=event)"
    NoSession --> HybridSession : "new(path, misp_event)"
    
    FileSession --> FileSession : "new(path=other_file)"
    FileSession --> HybridSession : "new(misp_event=event)"
    FileSession --> NoSession : "close()"
    
    MispSession --> MispSession : "new(misp_event=other_event)"  
    MispSession --> HybridSession : "new(path=file_path)"
    MispSession --> NoSession : "close()"
    
    HybridSession --> FileSession : "new(path=file_path)"
    HybridSession --> MispSession : "new(misp_event=event)"
    HybridSession --> NoSession : "close()"
    
    FileSession --> SwitchedSession : "switch(other_session)"
    MispSession --> SwitchedSession : "switch(other_session)"
    HybridSession --> SwitchedSession : "switch(other_session)"
    SwitchedSession --> FileSession : "Previous Session"
    SwitchedSession --> MispSession : "Previous Session"
    SwitchedSession --> HybridSession : "Previous Session"
```

### Session Creation

New sessions are created through the `Sessions.new()` method, which handles three scenarios:

1. **File-only sessions**: `new(path="/path/to/file")`
2. **MISP-only sessions**: `new(misp_event=misp_obj)`  
3. **Hybrid sessions**: `new(path="/path/to/file", misp_event=misp_obj)`

The method automatically handles database lookups for file metadata and prevents duplicate sessions for the same file by removing existing sessions with matching SHA256 hashes.

**Sources:** [viper/core/session.py:68-128]()

### Session State Queries

The system provides multiple methods to query session state:

```python
# Check if any session is active
__sessions__.is_set()

# Check if current session has a file
__sessions__.is_attached_file(quiet=False)

# Check if current session has MISP event  
__sessions__.is_attached_misp(quiet=False)
```

**Sources:** [viper/core/session.py:32-62]()

## Console Integration

Session state directly affects the console user interface, providing contextual information in the command prompt and enabling session-aware command execution.

```mermaid
flowchart TD
    subgraph "Console Prompt Generation"
        PS["Prompt Start"] --> PC["Project Check"]
        PC --> SC["Session Check"]
        SC --> FC["File Check"]
        FC --> MC["MISP Check"]
        MC --> DC["Database Check"]
        DC --> PF["Prompt Format"]
    end
    
    subgraph "Session Context Display"
        PF --> P1["project_name viper > "]
        PF --> P2["project_name viper filename > "]
        PF --> P3["project_name viper filename [MISP event_id] > "]
        PF --> P4["project_name viper filename [not stored] > "]
    end
    
    subgraph "Command Processing"
        CMD["User Command"] --> KW["Keyword Replacement"]
        KW --> CHK["$self → current.file.path"]
        CHK --> EXEC["Command Execution"]
    end
```

The console integrates with sessions in several ways:

### Prompt Customization
The command prompt reflects current session state, showing project name, filename, MISP event information, and storage status.

**Sources:** [viper/core/ui/console.py:220-248]()

### Keyword Substitution
The `$self` keyword is automatically replaced with the current session file path during command processing.

**Sources:** [viper/core/ui/console.py:91-103]()

### Analysis Output Storage
When `cfg.modules.store_output` is enabled, command and module outputs are automatically stored in the database associated with the current session file.

**Sources:** [viper/core/ui/console.py:324-329]()

## Global Session Instance

The session management system uses a singleton pattern through the global `__sessions__` instance, ensuring consistent state across all components of the framework.

```mermaid
graph LR
    subgraph "Framework Components"
        CONSOLE["Console"] --> SESSIONS["__sessions__"]
        COMMANDS["Commands"] --> SESSIONS
        MODULES["Modules"] --> SESSIONS
        WEB["Web Interface"] --> SESSIONS
        API["REST API"] --> SESSIONS
    end
    
    subgraph "Session State"
        SESSIONS --> CURRENT["current: Session"]
        SESSIONS --> LIST["sessions: list[Session]"]
        SESSIONS --> FIND["find: search_results"]
    end
    
    subgraph "Session Data"
        CURRENT --> FILE["file: File"]
        CURRENT --> MISP["misp_event: MispEvent"]
    end
```

This global instance is imported and used throughout the codebase to access current session state, enabling commands and modules to operate on the currently selected file or MISP event without requiring explicit parameter passing.

**Sources:** [viper/core/session.py:130](), [viper/core/ui/console.py:18](), [viper/core/ui/console.py:95-98]()

## Database Integration

Sessions integrate closely with the database system to provide persistent storage of file metadata, analysis results, and relationship tracking.

When a new file session is created, the system automatically queries the database for existing records matching the file's SHA256 hash. If found, the session file object is populated with database metadata including ID, stored filename, tags, and parent-child relationships.

**Sources:** [viper/core/session.py:86-95](), [viper/core/database.py:531-589]()

---

# Page: Database and Storage

# Database and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [viper/common/autorun.py](viper/common/autorun.py)
- [viper/core/database.py](viper/core/database.py)
- [viper/core/project.py](viper/core/project.py)
- [viper/core/storage.py](viper/core/storage.py)
- [viper/core/ui/commands.py](viper/core/ui/commands.py)
- [viper/core/ui/console.py](viper/core/ui/console.py)

</details>



This section covers Viper's database and storage systems, which provide persistent storage for file metadata, analysis results, and binary samples. These systems work together to maintain organized repositories of malware samples with associated metadata, tags, notes, and analysis results across isolated project environments.

For information about project isolation and workspace management, see [Project System](#3.4). For details about session management and how files are loaded from storage, see [Session Management](#3.2).

## Database Architecture

Viper uses SQLAlchemy ORM to provide a database-agnostic storage layer for file metadata and analysis results. The system supports SQLite (default), MySQL, and PostgreSQL backends.

### Database Schema

The database schema consists of four main tables with relationships that enable comprehensive malware sample management:

```mermaid
erDiagram
    Malware {
        int id PK
        string name
        int size
        string type
        string mime
        string md5
        string crc32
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
    
    Association {
        int tag_id FK
        int note_id FK
        int malware_id FK
        int analysis_id FK
    }
    
    Malware ||--o{ Association : "has"
    Tag ||--o{ Association : "tagged_in"
    Note ||--o{ Association : "attached_to"
    Analysis ||--o{ Association : "belongs_to"
    Malware ||--o{ Malware : "parent_child"
```

**Database Schema Relationships**
Sources: [viper/core/database.py:33-40](), [viper/core/database.py:43-86](), [viper/core/database.py:123-142](), [viper/core/database.py:144-165](), [viper/core/database.py:167-189]()

### Core Database Classes

The `Database` class provides the main interface for all database operations:

```mermaid
classDiagram
    class Database {
        +supports_projects: bool
        +engine: SQLAlchemy Engine
        +Session: sessionmaker
        +added_ids: dict
        +copied_id_sha256: list
        +__init__()
        +_connect_database(connection)
        +add(obj, name, tags, parent_sha, notes_body, notes_title)
        +find(key, value, offset)
        +add_tags(sha256, tags)
        +add_note(sha256, title, body)
        +add_analysis(sha256, cmd_line, results)
        +copy(id, src_project, dst_project, ...)
        +get_sample_count()
    }
    
    class Malware {
        +id: int
        +name: string
        +size: int
        +md5: string
        +sha256: string
        +created_at: datetime
        +parent_id: int
        +to_dict()
        +__init__(md5, crc32, sha1, sha256, sha512, size, ...)
    }
    
    class Tag {
        +id: int
        +tag: string
        +to_dict()
        +__init__(tag)
    }
    
    class Note {
        +id: int
        +title: string
        +body: text
        +to_dict()
        +__init__(title, body)
    }
    
    class Analysis {
        +id: int
        +cmd_line: string
        +results: text
        +stored_at: datetime
        +to_dict()
        +__init__(cmd_line, results)
    }
    
    Database --> Malware : manages
    Database --> Tag : manages
    Database --> Note : manages
    Database --> Analysis : manages
```

**Database Class Architecture**
Sources: [viper/core/database.py:191-211](), [viper/core/database.py:227-421](), [viper/core/database.py:531-589]()

### Database Connection Management

The database system supports multiple backend types with automatic configuration based on connection strings:

```mermaid
flowchart TD
    Config["__config__.database.connection"] --> ConnCheck{Connection Type?}
    
    ConnCheck -->|"mysql+pymysql://"| MySQL["MySQL with PyMySQL<br/>create_engine(connection)"]
    ConnCheck -->|"mysql://"| MySQLBase["MySQL Base<br/>check_same_thread: False"]
    ConnCheck -->|"postgresql://"| PostgreSQL["PostgreSQL<br/>sslmode: disable"]
    ConnCheck -->|Empty/Other| SQLite["SQLite<br/>__project__.path/viper.db<br/>NullPool"]
    
    SQLite --> ProjectSupport["supports_projects = True"]
    MySQL --> NoProjectSupport["supports_projects = False"]
    MySQLBase --> NoProjectSupport
    PostgreSQL --> NoProjectSupport
    
    ProjectSupport --> Engine["SQLAlchemy Engine"]
    NoProjectSupport --> Engine
    
    Engine --> Metadata["Base.metadata.create_all()"]
    Engine --> SessionMaker["sessionmaker(bind=engine)"]
```

**Database Connection Flow**
Sources: [viper/core/database.py:215-226](), [viper/core/database.py:194-207]()

## File Storage System

Viper implements a hash-based file storage system that organizes binary samples using their SHA256 hashes to prevent duplication and enable efficient retrieval.

### Storage Directory Structure

Files are stored in a hierarchical directory structure based on the first four characters of their SHA256 hash:

```mermaid
flowchart TD
    ProjectPath["__project__.get_path()"] --> Binaries["binaries/"]
    
    Binaries --> Level1["[sha256[0]]/"]
    Level1 --> Level2["[sha256[1]]/"]
    Level2 --> Level3["[sha256[2]]/"]
    Level3 --> Level4["[sha256[3]]/"]
    Level4 --> File["[full_sha256]"]
    
    Example["Example:<br/>SHA256: abcd1234..."] --> ExamplePath["binaries/a/b/c/d/abcd1234..."]
```

**Hash-based Storage Structure**
Sources: [viper/core/storage.py:18-30](), [viper/core/storage.py:44-52]()

### Storage Operations

The storage system provides two primary operations for managing binary files:

```mermaid
sequenceDiagram
    participant Client
    participant Storage as "storage.py"
    participant FileSystem as "File System"
    participant Project as "__project__"
    
    Note over Client,Project: Store Sample Flow
    Client->>Storage: store_sample(file_object)
    Storage->>Project: get_path()
    Project-->>Storage: project_path
    Storage->>Storage: build hash-based path
    Storage->>FileSystem: makedirs() if needed
    Storage->>FileSystem: write file chunks
    FileSystem-->>Storage: file_path
    Storage-->>Client: file_path
    
    Note over Client,Project: Retrieve Sample Flow  
    Client->>Storage: get_sample_path(sha256)
    Storage->>Project: get_path()
    Project-->>Storage: project_path
    Storage->>Storage: build hash-based path
    Storage->>FileSystem: check if exists
    FileSystem-->>Storage: path or None
    Storage-->>Client: path or None
```

**Storage Operations Flow**
Sources: [viper/core/storage.py:11-41](), [viper/core/storage.py:43-58]()

## Project Isolation

Both database and storage systems are isolated per project, ensuring complete data separation between different analysis workspaces.

### Project-based Data Organization

```mermaid
flowchart TD
    BaseStorage["Base Storage Path<br/>~/.viper or config path"] --> DefaultDB["default/<br/>viper.db"]
    BaseStorage --> DefaultBin["default/<br/>binaries/"]
    
    BaseStorage --> ProjectsDir["projects/"]
    ProjectsDir --> Project1["project1/<br/>viper.db"]
    ProjectsDir --> Project1Bin["project1/<br/>binaries/"]
    ProjectsDir --> Project2["project2/<br/>viper.db"]
    ProjectsDir --> Project2Bin["project2/<br/>binaries/"]
    
    DefaultDB --> DefaultData["Default Project<br/>Samples & Metadata"]
    DefaultBin --> DefaultFiles["Default Project<br/>Binary Files"]
    
    Project1 --> Project1Data["Project1<br/>Samples & Metadata"]
    Project1Bin --> Project1Files["Project1<br/>Binary Files"]
    
    Project2 --> Project2Data["Project2<br/>Samples & Metadata"]
    Project2Bin --> Project2Files["Project2<br/>Binary Files"]
```

**Project Isolation Structure**
Sources: [viper/core/project.py:46-58](), [viper/core/project.py:72-74](), [viper/core/database.py:223-225]()

### Cross-Project Operations

The database system supports copying samples and metadata between projects while maintaining referential integrity:

```mermaid
sequenceDiagram
    participant Client
    participant Database
    participant SrcProject as "Source Project"
    participant DstProject as "Dest Project"
    participant Storage
    
    Client->>Database: copy(id, src_project, dst_project)
    Database->>SrcProject: __project__.open(src_project)
    Database->>Database: query malware with relationships
    Database->>Storage: get_sample_path(sha256)
    Storage-->>Database: sample_path
    Database->>Database: load File(sample_path)
    
    Database->>DstProject: __project__.open(dst_project)
    Database->>Database: Database() # new instance
    Database->>Database: add(sample)
    Database->>Storage: store_sample(sample)
    
    alt copy_analysis
        Database->>Database: copy analysis records
    end
    
    alt copy_notes
        Database->>Database: copy note records
    end
    
    alt copy_tags
        Database->>Database: copy tag associations
    end
    
    alt copy_children
        Database->>Database: recursively copy child samples
    end
    
    Database->>SrcProject: __project__.open(src_project)
```

**Cross-Project Copy Operations**
Sources: [viper/core/database.py:422-486]()

## Integration with Core Systems

The database and storage systems integrate tightly with Viper's command system, session management, and analysis modules.

### Command System Integration

```mermaid
flowchart LR
    Commands["Commands.__init__()"] --> DBInit["Database().__init__()"]
    
    Console["Console.start()"] --> Logo["logo()"]
    Logo --> DBCount["db.get_sample_count()"]
    Logo --> DBTest["db.find('all')"]
    
    CommandExec["Command Execution"] --> SessionCheck["__sessions__.is_set()"]
    SessionCheck -->|True| DBQuery["Database().find(sha256)"]
    DBQuery --> StoredCheck["Check if [not stored]"]
    
    ModuleExec["Module Execution"] --> StoreOutput{"cfg.modules.store_output?"}
    StoreOutput -->|True| AddAnalysis["Database().add_analysis()"]
```

**Command System Database Integration**
Sources: [viper/core/ui/commands.py:12-15](), [viper/core/ui/console.py:41-46](), [viper/core/ui/console.py:224-231](), [viper/core/ui/console.py:324-328]()

### Analysis Storage Integration

Analysis results from modules are automatically stored in the database when configured:

```mermaid
sequenceDiagram
    participant Module as "Analysis Module"
    participant Console
    participant Database
    participant Session as "__sessions__"
    
    Module->>Module: run() # execute analysis
    Module->>Console: return results
    Console->>Console: check cfg.modules.store_output
    Console->>Session: __sessions__.is_set()
    Session-->>Console: True
    Console->>Session: __sessions__.current.file.sha256
    Session-->>Console: sha256
    Console->>Database: add_analysis(sha256, cmd_line, output)
    Database->>Database: JSON.dumps(results)
    Database->>Database: store in Analysis table
```

**Analysis Storage Flow**
Sources: [viper/core/ui/console.py:324-328](), [viper/core/database.py:661-677](), [viper/common/autorun.py:55-56]()

## Data Operations

The database system provides comprehensive CRUD operations and search capabilities for managing malware samples and associated metadata.

### Search and Query Operations

The `find()` method supports multiple search criteria:

| Search Key | Description | Example |
|------------|-------------|---------|
| `all` | Retrieve all samples | `find('all')` |
| `md5`/`sha1`/`sha256` | Hash-based lookup | `find('sha256', hash_value)` |
| `name` | Filename pattern matching | `find('name', '*.exe')` |
| `tag` | Tag-based filtering | `find('tag', 'malware')` |
| `type` | File type matching | `find('type', 'PE32')` |
| `mime` | MIME type filtering | `find('mime', 'application')` |
| `note` | Note content search | `find('note', 'packed')` |
| `latest` | Most recent samples | `find('latest', 10)` |
| `any` | Multi-field search | `find('any', 'virus')` |

**Search Operations Reference**
Sources: [viper/core/database.py:531-589]()

### Tag Management Operations

```mermaid
flowchart TD
    AddTags["add_tags(sha256, tags)"] --> ParseTags{"Parse tag format"}
    ParseTags -->|String with commas| Split["tags.split(',')"]
    ParseTags -->|String with spaces| SplitSpace["tags.split()"]
    ParseTags -->|List| UseDirect["Use directly"]
    
    Split --> ProcessTag["For each tag"]
    SplitSpace --> ProcessTag
    UseDirect --> ProcessTag
    
    ProcessTag --> CreateTag["Tag(tag)"]
    CreateTag --> TryAdd["Try add to malware.tag"]
    TryAdd -->|Success| Commit["session.commit()"]
    TryAdd -->|IntegrityError| FindExisting["Find existing tag"]
    FindExisting --> AddExisting["Add existing to malware"]
    
    Commit --> Success["Tag added"]
    AddExisting --> Success
```

**Tag Management Flow**
Sources: [viper/core/database.py:227-260](), [viper/core/database.py:271-296]()

---

# Page: Project System

# Project System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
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



The Project System provides workspace isolation for malware analysis collections in Viper. Each project maintains its own database, file storage, command history, and configuration, allowing researchers to organize samples by campaign, family, or investigation. For information about session management within a project, see [Session Management](#3.2). For details about the underlying storage mechanisms, see [Database and Storage](#3.3).

## Project Architecture

The project system is built around the `Project` class and global `__project__` instance, providing complete data isolation between different analysis workspaces.

### Core Project Structure

```mermaid
graph TB
    subgraph "Project Manager"
        PROJECT_CLASS["Project class"]
        GLOBAL_PROJECT["__project__ (global instance)"]
        GET_PROJECT_LIST["get_project_list()"]
    end
    
    subgraph "Project Data"
        PROJECT_PATH["project.path"]
        PROJECT_NAME["project.name"] 
        BASE_PATH["project.base_path"]
    end
    
    subgraph "Storage Structure"
        VIPER_DIR["~/.viper/ (base_path)"]
        DEFAULT_PROJECT["default project (base_path)"]
        PROJECTS_DIR["projects/ directory"]
        NAMED_PROJECT["projects/{name}/ (named projects)"]
    end
    
    subgraph "Project Contents"
        VIPER_DB["viper.db (SQLite database)"]
        BINARIES_DIR["binaries/ (file storage)"]
        HISTORY_FILE["history (command history)"]
        LOG_FILE["viper.log"]
    end
    
    PROJECT_CLASS --> GLOBAL_PROJECT
    GLOBAL_PROJECT --> PROJECT_PATH
    GLOBAL_PROJECT --> PROJECT_NAME
    GLOBAL_PROJECT --> BASE_PATH
    
    BASE_PATH --> VIPER_DIR
    VIPER_DIR --> DEFAULT_PROJECT
    VIPER_DIR --> PROJECTS_DIR
    PROJECTS_DIR --> NAMED_PROJECT
    
    DEFAULT_PROJECT --> VIPER_DB
    DEFAULT_PROJECT --> BINARIES_DIR
    DEFAULT_PROJECT --> HISTORY_FILE
    DEFAULT_PROJECT --> LOG_FILE
    
    NAMED_PROJECT --> VIPER_DB
    NAMED_PROJECT --> BINARIES_DIR
    NAMED_PROJECT --> HISTORY_FILE
    NAMED_PROJECT --> LOG_FILE
```

Sources: [viper/core/project.py:17-95](), [viper/core/database.py:223-225]()

### Project Initialization and Configuration

```mermaid
graph LR
    subgraph "Initialization Flow"
        INIT["Project.__init__()"]
        CONFIG_CHECK["cfg.paths.storage_path check"]
        PATH_SETUP["Path setup"]
        DIR_CREATE["Directory creation"]
        LOG_INIT["Logger initialization"]
    end
    
    subgraph "Configuration Sources"
        CFG_STORAGE["cfg.paths.storage_path"]
        HOME_VIPER["~/.viper (default)"]
        CFG_LOGGING["cfg.logging settings"]
    end
    
    subgraph "File System Setup"
        BASE_PATH_DIR["base_path directory"]
        VIPER_LOG["viper.log"]
        PROJECTS_SUBDIR["projects/ subdirectory"]
    end
    
    INIT --> CONFIG_CHECK
    CONFIG_CHECK --> PATH_SETUP
    PATH_SETUP --> DIR_CREATE
    DIR_CREATE --> LOG_INIT
    
    CONFIG_CHECK --> CFG_STORAGE
    CONFIG_CHECK --> HOME_VIPER
    LOG_INIT --> CFG_LOGGING
    
    DIR_CREATE --> BASE_PATH_DIR
    LOG_INIT --> VIPER_LOG
    PATH_SETUP --> PROJECTS_SUBDIR
```

Sources: [viper/core/project.py:18-44](), [viper/core/config.py]()

## Project Lifecycle

### Project Creation and Opening

Projects are created implicitly when opened for the first time. The `open()` method handles both existing and new projects.

```mermaid
graph TD
    subgraph "Project Opening Flow"
        OPEN_CALL["project.open(name)"]
        NAME_CHECK{"name == 'default'?"}
        DEFAULT_PATH["path = base_path"]
        NAMED_PATH["path = base_path/projects/name"]
        PATH_EXISTS{"os.path.exists(path)?"}
        CREATE_DIRS["os.makedirs(path)"]
        SET_ATTRIBUTES["Set project.name and project.path"]
    end
    
    OPEN_CALL --> NAME_CHECK
    NAME_CHECK -->|Yes| DEFAULT_PATH
    NAME_CHECK -->|No| NAMED_PATH
    DEFAULT_PATH --> SET_ATTRIBUTES
    NAMED_PATH --> PATH_EXISTS
    PATH_EXISTS -->|No| CREATE_DIRS
    PATH_EXISTS -->|Yes| SET_ATTRIBUTES
    CREATE_DIRS --> SET_ATTRIBUTES
```

Sources: [viper/core/project.py:46-58]()

### Database Connection per Project

Each project maintains its own database instance, with SQLite databases stored within the project directory.

```mermaid
graph TB
    subgraph "Database Initialization"
        DB_INIT["Database.__init__()"]
        CONFIG_CHECK["cfg.database.connection check"]
        CONNECTION_TYPE{"Connection type?"}
        SQLITE_PATH["SQLite: __project__.get_path()/viper.db"]
        EXTERNAL_DB["External: cfg.database.connection"]
        ENGINE_CREATE["create_engine()"]
        SCHEMA_CREATE["Base.metadata.create_all()"]
    end
    
    subgraph "Project-Database Relationship"
        PROJECT_PATH["__project__.get_path()"]
        DB_PATH["viper.db"]
        SUPPORTS_PROJECTS["supports_projects = True (SQLite only)"]
    end
    
    DB_INIT --> CONFIG_CHECK
    CONFIG_CHECK --> CONNECTION_TYPE
    CONNECTION_TYPE -->|SQLite/Empty| SQLITE_PATH
    CONNECTION_TYPE -->|MySQL/PostgreSQL| EXTERNAL_DB
    SQLITE_PATH --> ENGINE_CREATE
    EXTERNAL_DB --> ENGINE_CREATE
    ENGINE_CREATE --> SCHEMA_CREATE
    
    SQLITE_PATH --> PROJECT_PATH
    PROJECT_PATH --> DB_PATH
    SQLITE_PATH --> SUPPORTS_PROJECTS
```

Sources: [viper/core/database.py:194-225]()

## Data Isolation

### Storage Isolation

Each project maintains complete isolation of data, ensuring that malware samples, analysis results, and metadata do not cross project boundaries.

| Data Type | Location | Isolation Level |
|-----------|----------|-----------------|
| Database | `{project_path}/viper.db` | Complete |
| Binary Files | `{project_path}/binaries/` | Complete |
| Command History | `{project_path}/history` | Complete |
| Log Files | `{project_path}/viper.log` | Configurable |
| YARA Rules | `{project_path}/yara/` | Complete |

Sources: [viper/core/project.py:66-70](), [viper/core/ui/console.py:203-211](), [viper/core/database.py:223-225]()

### Session and Command Integration

```mermaid
graph LR
    subgraph "Command System Integration"
        CONSOLE["Console"]
        PROJECT_PROMPT["Project name in prompt"]
        HISTORY_FILE["Project-specific history"]
        TAB_COMPLETION["Tab completion for projects"]
    end
    
    subgraph "Database Commands"
        FIND_CMD["find command"]
        STORE_CMD["store command"] 
        TAGS_CMD["tags command"]
        NOTES_CMD["notes command"]
    end
    
    subgraph "Project-Specific Data"
        PROJECT_DB["Project database"]
        PROJECT_STORAGE["Project file storage"]
        PROJECT_METADATA["Project metadata"]
    end
    
    CONSOLE --> PROJECT_PROMPT
    CONSOLE --> HISTORY_FILE
    CONSOLE --> TAB_COMPLETION
    
    FIND_CMD --> PROJECT_DB
    STORE_CMD --> PROJECT_STORAGE
    TAGS_CMD --> PROJECT_DB
    NOTES_CMD --> PROJECT_DB
    
    PROJECT_DB --> PROJECT_METADATA
    PROJECT_STORAGE --> PROJECT_METADATA
```

Sources: [viper/core/ui/console.py:135-137](), [viper/core/ui/console.py:221-222]()

## Cross-Project Operations

### Project Listing and Switching

The system provides utilities for discovering and switching between projects.

```mermaid
graph TB
    subgraph "Project Discovery"
        GET_PROJECT_LIST["get_project_list()"]
        PROJECTS_PATH["__project__.get_projects_path()"]
        LIST_DIRS["os.listdir(projects_path)"]
        FILTER_DIRS["Filter directories only"]
        ADD_DEFAULT["Add 'default' to list"]
        SORT_LIST["Sort project list"]
    end
    
    subgraph "Project Switching"
        PROJECTS_CMD["projects command"]
        SWITCH_ARG["--switch argument"]
        PROJECT_OPEN["__project__.open(name)"]
        DB_REINIT["Database reinitialization"]
    end
    
    GET_PROJECT_LIST --> PROJECTS_PATH
    PROJECTS_PATH --> LIST_DIRS
    LIST_DIRS --> FILTER_DIRS
    FILTER_DIRS --> ADD_DEFAULT
    ADD_DEFAULT --> SORT_LIST
    
    PROJECTS_CMD --> SWITCH_ARG
    SWITCH_ARG --> PROJECT_OPEN
    PROJECT_OPEN --> DB_REINIT
```

Sources: [viper/core/project.py:79-94](), [viper/core/ui/cmd/projects.py]()

### Sample Copy Operations

The database provides functionality to copy samples and their associated data between projects.

```mermaid
graph TD
    subgraph "Copy Operation Flow"
        COPY_START["Database.copy()"]
        SRC_PROJECT["Open source project"]
        LOAD_SAMPLE["Load sample from DB/storage"]
        DST_PROJECT["Switch to destination project"]
        STORE_SAMPLE["Store sample in destination"]
        COPY_METADATA{"Copy metadata?"}
        COPY_ANALYSIS["Copy analysis results"]
        COPY_NOTES["Copy notes"]
        COPY_TAGS["Copy tags"]
        COPY_CHILDREN{"Copy children?"}
        RECURSIVE_COPY["Recursive copy of child samples"]
        RESTORE_PROJECT["Switch back to source project"]
    end
    
    subgraph "Metadata Types"
        ANALYSIS_DATA["Analysis results"]
        NOTES_DATA["Sample notes"]
        TAGS_DATA["Sample tags"]
        PARENT_CHILD["Parent-child relationships"]
    end
    
    COPY_START --> SRC_PROJECT
    SRC_PROJECT --> LOAD_SAMPLE
    LOAD_SAMPLE --> DST_PROJECT
    DST_PROJECT --> STORE_SAMPLE
    STORE_SAMPLE --> COPY_METADATA
    COPY_METADATA -->|Yes| COPY_ANALYSIS
    COPY_ANALYSIS --> COPY_NOTES
    COPY_NOTES --> COPY_TAGS
    COPY_TAGS --> COPY_CHILDREN
    COPY_CHILDREN -->|Yes| RECURSIVE_COPY
    COPY_CHILDREN -->|No| RESTORE_PROJECT
    RECURSIVE_COPY --> RESTORE_PROJECT
    
    COPY_ANALYSIS --> ANALYSIS_DATA
    COPY_NOTES --> NOTES_DATA
    COPY_TAGS --> TAGS_DATA
    RECURSIVE_COPY --> PARENT_CHILD
```

Sources: [viper/core/database.py:422-486]()

The project system ensures complete workspace isolation while providing mechanisms for cross-project data transfer when needed. Each project operates as an independent malware analysis environment with its own database, storage, and command history.

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [viper/common/abstracts.py](viper/common/abstracts.py)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)

</details>



This document covers Viper's plugin architecture, which provides the framework's extensibility mechanism through two distinct plugin types: commands and modules. The plugin system handles automatic discovery, loading, and execution of both built-in and external functionality.

For information about using specific commands, see [Command Line Interface](#4.1). For details about creating custom modules, see [Creating Modules](#6.2).

## Overview

Viper's plugin architecture is built around two fundamental concepts:

- **Commands**: System-level operations that provide core functionality (file management, project operations, etc.)
- **Modules**: Analysis tools that perform specific malware analysis tasks

The plugin system automatically discovers and loads plugins at startup, providing a consistent interface for both built-in and external extensions.

**Plugin Discovery and Loading Process**

```mermaid
graph TB
    startup["System Startup"]
    load_commands["load_commands()"]
    load_modules["load_modules()"]
    
    cmd_scan["pkgutil.walk_packages()<br/>viper.core.ui.cmd"]
    mod_scan["pkgutil.walk_packages()<br/>modules directory"]
    
    cmd_inspect["inspect.getmembers()<br/>Find Command subclasses"]
    mod_inspect["inspect.getmembers()<br/>Find Module subclasses"]
    
    cmd_registry["commands registry<br/>dict[str, dict]"]
    mod_registry["__modules__<br/>dict[str, dict]"]
    
    startup --> load_commands
    startup --> load_modules
    
    load_commands --> cmd_scan
    load_modules --> mod_scan
    
    cmd_scan --> cmd_inspect
    mod_scan --> mod_inspect
    
    cmd_inspect --> cmd_registry
    mod_inspect --> mod_registry
```

Sources: [viper/core/plugins.py:19-50](), [viper/core/plugins.py:53-87]()

## Plugin Types

### Commands

Commands are built-in system operations that inherit from the `Command` base class. They handle core framework functionality like file operations, project management, and system information.

**Command Class Architecture**

```mermaid
graph TB
    Command["Command<br/>(viper.common.abstracts)"]
    ArgumentParser["ArgumentParser<br/>(viper.common.abstracts)"]
    
    subgraph "Built-in Commands"
        Help["Help<br/>cmd='help'"]
        About["About<br/>cmd='about'"]
        UpdateModules["UpdateModules<br/>cmd='update-modules'"]
        BuiltinCmd["... other commands"]
    end
    
    subgraph "Command Interface"
        cmd_attr["cmd: str"]
        description_attr["description: str"]
        run_method["run(*args)"]
        parser_attr["parser: ArgumentParser"]
        log_method["log(event_type, data)"]
    end
    
    Command --> Help
    Command --> About
    Command --> UpdateModules
    Command --> BuiltinCmd
    
    Command --> cmd_attr
    Command --> description_attr
    Command --> run_method
    Command --> parser_attr
    Command --> log_method
    
    ArgumentParser --> parser_attr
```

Commands are loaded from [viper/core/ui/cmd/]() and must define:
- `cmd`: Command name identifier
- `description`: Help text description
- `run()`: Main execution method

Sources: [viper/common/abstracts.py:26-44](), [viper/core/plugins.py:19-50]()

### Modules

Modules are analysis tools that inherit from the `Module` base class. They perform specific malware analysis tasks and can be either built-in or external.

**Module Class Architecture**

```mermaid
graph TB
    Module["Module<br/>(viper.common.abstracts)"]
    ArgumentParser["ArgumentParser<br/>(viper.common.abstracts)"]
    
    subgraph "Module Interface"
        cmd_attr["cmd: str"]
        description_attr["description: str"]
        run_method["run()"]
        set_commandline["set_commandline(command)"]
        parser_attr["parser: ArgumentParser"]
        categories_attr["categories: list"]
    end
    
    subgraph "External Modules"
        lief_mod["LIEF Module<br/>Binary Analysis"]
        office_mod["Office Module<br/>Document Analysis"]
        pe_mod["PE Module<br/>PE32 Analysis"]
        custom_mod["Custom Modules<br/>User-defined"]
    end
    
    Module --> cmd_attr
    Module --> description_attr
    Module --> run_method
    Module --> set_commandline
    Module --> parser_attr
    Module --> categories_attr
    
    Module --> lief_mod
    Module --> office_mod
    Module --> pe_mod
    Module --> custom_mod
    
    ArgumentParser --> parser_attr
```

Modules extend the base functionality with:
- `categories`: Module classification tags
- `set_commandline()`: Command line argument handling
- Analysis-specific functionality

Sources: [viper/common/abstracts.py:46-78](), [viper/core/plugins.py:53-87]()

## Plugin Discovery Process

### Command Discovery

The `load_commands()` function discovers commands through filesystem scanning:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `pkgutil.walk_packages()` | Scan [viper/core/ui/cmd/]() directory |
| 2 | `importlib.import_module()` | Import each command module |
| 3 | `inspect.getmembers()` | Find classes in imported modules |
| 4 | `issubclass(Command)` | Filter for Command subclasses |
| 5 | Registry creation | Store command metadata and callable |

**Command Loading Implementation**

```mermaid
graph LR
    cmd_path["viper.core.ui.cmd"]
    pkgutil["pkgutil.walk_packages()"]
    importlib["importlib.import_module()"]
    inspect_mod["inspect.getmembers()"]
    issubclass_check["issubclass(Command)"]
    registry["plugins[cmd] = {<br/>obj: run,<br/>description: str,<br/>parser_args: dict<br/>}"]
    
    cmd_path --> pkgutil
    pkgutil --> importlib
    importlib --> inspect_mod
    inspect_mod --> issubclass_check
    issubclass_check --> registry
```

Sources: [viper/core/plugins.py:19-50]()

### Module Discovery

The `load_modules()` function discovers modules from the configured module path:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `sys.path.insert()` | Add module_path to Python path |
| 2 | `import modules` | Import modules package |
| 3 | `pkgutil.walk_packages()` | Scan modules directory |
| 4 | `inspect.getmembers()` | Find Module subclasses |
| 5 | `__modules__` global | Store in global registry |

**Module Path Configuration Flow**

```mermaid
graph TB
    config_file["viper.conf<br/>[paths] module_path"]
    cfg_paths["cfg.paths.module_path"]
    default_path["~/.viper (default)"]
    sys_path["sys.path.insert(0, path)"]
    import_modules["import modules"]
    module_scan["pkgutil.walk_packages()"]
    modules_registry["__modules__ global"]
    
    config_file --> cfg_paths
    cfg_paths --> default_path
    default_path --> sys_path
    sys_path --> import_modules
    import_modules --> module_scan
    module_scan --> modules_registry
```

Sources: [viper/core/plugins.py:53-87](), [viper/core/config.py:74-78]()

## Abstract Base Classes

### Command Base Class

The `Command` class provides the foundation for all system commands:

```python
class Command(object):
    cmd = ""                    # Command identifier
    description = ""            # Help text
    command_line = []          # Command line arguments
    args = None                # Parsed arguments
    authors = []               # Author information
    output = []                # Output log
    fs_path_completion = False # File path completion support
```

Key methods:
- `__init__()`: Initializes ArgumentParser
- `log(event_type, event_data)`: Output logging with console integration

Sources: [viper/common/abstracts.py:26-44]()

### Module Base Class

The `Module` class provides the foundation for all analysis modules:

```python
class Module(object):
    cmd = ''                   # Module command name
    description = ''           # Module description
    command_line = []         # Command arguments
    args = None               # Parsed arguments
    authors = []              # Author information
    output = []               # Output log
```

Key methods:
- `set_commandline(command)`: Set command line arguments
- `run()`: Execute module with argument parsing
- `usage()`, `help()`: Display usage and help information

Sources: [viper/common/abstracts.py:46-78]()

### ArgumentParser Integration

Both base classes use a custom `ArgumentParser` that integrates with Viper's exception handling:

**ArgumentParser Exception Flow**

```mermaid
graph LR
    ArgumentParser["ArgumentParser<br/>(custom)"]
    methods["print_usage()<br/>print_help()<br/>error()<br/>exit()"]
    exception["ArgumentErrorCallback"]
    logging["log() method"]
    console_output["console output"]
    
    ArgumentParser --> methods
    methods --> exception
    exception --> logging
    logging --> console_output
```

Sources: [viper/common/abstracts.py:11-24]()

## Plugin Registration

### Command Registration

Commands are registered in a dictionary structure returned by `load_commands()`:

```python
plugins[member_object.cmd] = dict(
    obj=instance.run,                              # Callable function
    description=instance.description,              # Help text
    parser_args=get_argparse_parser_actions(...), # Argument metadata
    fs_path_completion=instance.fs_path_completion # Completion support
)
```

### Module Registration

Modules are stored in the global `__modules__` dictionary:

```python
plugins[member_object.cmd] = dict(
    obj=member_object,                           # Class object
    description=member_object.description,       # Help text
    categories=getattr(member_object, "categories", []), # Categories
    parser_args=get_argparse_parser_actions(...), # Arguments
    subparser_args=get_argparse_subparser_actions(...) # Subcommands
)
```

Sources: [viper/core/plugins.py:44-48](), [viper/core/plugins.py:81-85]()

## Configuration Integration

### Module Path Configuration

The plugin system integrates with Viper's configuration system for module discovery:

| Configuration | Default | Purpose |
|---------------|---------|---------|
| `[paths] module_path` | `~/.viper` | Directory containing external modules |
| Auto-creation | Yes | Creates directory if missing |
| Git integration | Yes | Supports `update-modules` command |

**Configuration Priority Flow**

```mermaid
graph TB
    viper_conf["viper.conf<br/>[paths] module_path"]
    config_check{"module_path<br/>configured?"}
    default_path["~/.viper"]
    create_dir["os.makedirs()"]
    sys_path_insert["sys.path.insert(0, path)"]
    load_modules_func["load_modules()"]
    
    viper_conf --> config_check
    config_check -->|No| default_path
    config_check -->|Yes| sys_path_insert
    default_path --> create_dir
    create_dir --> sys_path_insert
    sys_path_insert --> load_modules_func
```

Sources: [viper/core/config.py:74-78](), [viper/core/plugins.py:54-55]()

## Module Update System

The `update-modules` command demonstrates the plugin architecture's integration with external module management:

**Update Process Flow**

```mermaid
graph TB
    update_cmd["update-modules command"]
    module_path["cfg.paths.module_path"]
    git_check{"modules dir<br/>exists?"}
    git_clone["git clone viper-modules"]
    git_pull["git pull"]
    submodules["git submodule init/update"]
    pip_install["pip3 install -r requirements.txt"]
    restart_req["Restart required"]
    
    update_cmd --> module_path
    module_path --> git_check
    git_check -->|No| git_clone
    git_check -->|Yes| git_pull
    git_clone --> submodules
    git_pull --> submodules
    submodules --> pip_install
    pip_install --> restart_req
```

The update system demonstrates how external modules are managed separately from core functionality while integrating seamlessly with the plugin architecture.

Sources: [viper/core/ui/cmd/update-modules.py:23-59]()

## Error Handling

The plugin system includes comprehensive error handling:

- **Import Errors**: Modules that fail to import are skipped with warnings
- **Missing Dependencies**: Graceful degradation when optional dependencies are missing
- **Argument Parsing**: Custom ArgumentParser provides consistent error handling
- **Module Path Issues**: Automatic directory creation and fallback paths

**Error Handling Flow**

```mermaid
graph TB
    plugin_load["Plugin Loading"]
    import_try["try: import module"]
    import_except["ImportError exception"]
    print_warning["print_warning()"]
    continue_load["Continue loading other plugins"]
    
    plugin_load --> import_try
    import_try --> import_except
    import_except --> print_warning
    print_warning --> continue_load
```

Sources: [viper/core/plugins.py:34-36](), [viper/core/plugins.py:71-73]()

---

# Page: User Interfaces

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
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



The Command Line Interface (CLI) is Viper's primary interactive interface, providing a terminal-based environment for malware analysis and file management. This page covers the CLI's architecture, command processing, interactive features, and integration with Viper's core systems.

For information about the web-based interface, see [Web Interface](#4.2). For REST API usage, see [REST API](#4.3). For details about the underlying session management, see [Session Management](#3.2).

## CLI Architecture

The Viper CLI is built around the `Console` class which manages the interactive terminal session, command parsing, and execution flow. The CLI integrates with Viper's core systems through a well-defined architecture.

```mermaid
graph TB
    User["User Input"] --> Console["Console"]
    Console --> CommandParser["parse()"]
    CommandParser --> Commands["Commands()"]
    CommandParser --> Modules["__modules__"]
    
    Console --> SessionMgr["__sessions__"]
    Console --> ProjectMgr["__project__"]
    Console --> Database["Database()"]
    
    Commands --> CommandPlugins["Command Plugins"]
    CommandPlugins --> Analysis["Analysis"]
    CommandPlugins --> Notes["Notes"]
    CommandPlugins --> Open["Open"]
    CommandPlugins --> Store["Store"]
    CommandPlugins --> Find["Find"]
    
    Console --> Features["Interactive Features"]
    Features --> AutoComplete["Tab Completion"]
    Features --> History["Command History"]
    Features --> Keywords["Keyword Substitution"]
    Features --> Redirection["Output Redirection"]
```

**CLI System Architecture**

The `Console` class in [viper/core/ui/console.py:69-339]() serves as the main orchestrator, handling user input, command dispatch, and integration with core Viper systems.

Sources: [viper/core/ui/console.py:69-339](), [viper/core/ui/commands.py:9-16]()

## Command Processing Flow

The CLI processes commands through a multi-stage pipeline that handles parsing, validation, and execution:

```mermaid
graph TD
    Input["User Input"] --> KeywordSub["keywords()"]
    KeywordSub --> SpecialCheck{"Special Command?"}
    
    SpecialCheck -->|"exit/quit"| Terminate["stop()"]
    SpecialCheck -->|"!"| SystemCmd["os.system()"]
    SpecialCheck -->|";"| SplitCmd["Split Commands"]
    
    SpecialCheck -->|Normal| ParseCmd["parse()"]
    ParseCmd --> RootArgs["root, args"]
    
    RootArgs --> CommandCheck{"Built-in Command?"}
    CommandCheck -->|Yes| ExecCommand["cmd.commands[root]['obj'](*args)"]
    
    CommandCheck -->|No| ModuleCheck{"Module?"}
    ModuleCheck -->|Yes| ExecModule["module.run()"]
    ModuleCheck -->|No| NotFound["Command not recognized"]
    
    ExecCommand --> StoreOutput{"Store Output?"}
    ExecModule --> StoreOutput
    StoreOutput -->|Yes| Database["Database().add_analysis()"]
    
    SplitCmd --> ParseCmd
```

**Command Processing Pipeline**

The command processing begins with the `parse()` method which splits input into root command and arguments. The `keywords()` method handles special substitutions like `$self` for the current file path.

Sources: [viper/core/ui/console.py:76-89](), [viper/core/ui/console.py:91-103](), [viper/core/ui/console.py:296-337]()

## Built-in Commands

Viper provides a comprehensive set of built-in commands for file management, analysis, and system interaction. Commands inherit from the `Command` abstract class and provide argument parsing through `argparse`.

| Command Category | Commands | Purpose |
|------------------|----------|---------|
| File Operations | `open`, `store`, `export`, `delete` | File handling and storage |
| Search & Discovery | `find`, `info` | File discovery and metadata |
| Analysis Management | `analysis`, `notes`, `tags` | Analysis results and annotations |
| Session Management | `sessions`, `close` | Session control |
| Project Management | `projects`, `copy` | Project and workspace management |
| System | `help`, `about`, `clear`, `new` | System information and utilities |

### Command Implementation Pattern

Commands follow a consistent implementation pattern, as shown in the `Analysis` command:

```mermaid
graph LR
    AbstractCommand["Command"] --> ConcreteCommand["Analysis"]
    ConcreteCommand --> Parser["argparse.ArgumentParser"]
    ConcreteCommand --> RunMethod["run(*args)"]
    
    RunMethod --> ParseArgs["parser.parse_args()"]
    ParseArgs --> Validation["Session/DB validation"]
    Validation --> BusinessLogic["Command logic"]
    BusinessLogic --> Output["self.log()"]
```

**Command Implementation Architecture**

Commands use `argparse` for argument parsing and the `self.log()` method for consistent output formatting across different output types (info, error, success, table).

Sources: [viper/core/ui/cmd/analysis.py:13-77](), [viper/core/ui/cmd/notes.py:14-119]()

## Interactive Features

The CLI provides several interactive features to enhance user productivity and usability:

### Tab Completion

The CLI implements intelligent tab completion for commands, options, and context-specific values:

```mermaid
graph TD
    TabPress["Tab Key"] --> GetLine["readline.get_line_buffer()"]
    GetLine --> ParseLine["Parse current line"]
    
    ParseLine --> CommandCheck{"First word?"}
    CommandCheck -->|Yes| AllCommands["Commands + Modules"]
    
    CommandCheck -->|No| WordCheck{"Known command?"}
    WordCheck -->|Command| CommandOptions["Command parser args"]
    WordCheck -->|Module| ModuleOptions["Module parser/subparser args"]
    
    CommandOptions --> SpecialLogic{"Special completion?"}
    SpecialLogic -->|projects --switch| ProjectList["get_project_list()"]
    SpecialLogic -->|copy| ProjectList
    SpecialLogic -->|File commands| FileSystem["Filesystem paths"]
    
    AllCommands --> FilterMatch["Filter by text prefix"]
    CommandOptions --> FilterMatch
    ModuleOptions --> FilterMatch
    ProjectList --> FilterMatch
```

**Tab Completion Logic**

The completion system in [viper/core/ui/console.py:117-189]() provides context-aware suggestions based on the current command and cursor position.

Sources: [viper/core/ui/console.py:117-189](), [viper/core/project.py:79-94]()

### Command History and Session State

The CLI maintains persistent command history and displays rich session state information:

```mermaid
graph LR
    HistoryFile["Project history file"] --> Readline["readline module"]
    
    SessionState["Session State"] --> PromptGen["Prompt Generation"]
    PromptGen --> ProjectName["__project__.name"]
    PromptGen --> CurrentFile["__sessions__.current.file"]
    PromptGen --> MISPEvent["__sessions__.current.misp_event"]
    PromptGen --> StoredStatus["Database lookup"]
    
    ProjectName --> ColoredPrompt["Colored prompt"]
    CurrentFile --> ColoredPrompt
    MISPEvent --> ColoredPrompt
    StoredStatus --> ColoredPrompt
```

**Session State and History Management**

The prompt dynamically reflects the current project, open file, MISP event status, and whether the current file is stored in the database.

Sources: [viper/core/ui/console.py:196-254](), [viper/core/ui/console.py:220-247]()

## Command Execution and Output

### Output Redirection

The CLI supports output redirection to files using the `>` operator:

```python
# Example: Redirect module output to file
viper sample.exe > yara scan > results.txt

# Chained commands with redirection
viper > find name *.pdf; open --last 1; pdf id > analysis.txt
```

The redirection logic is handled in [viper/core/ui/console.py:274-282]().

### Command Chaining

Multiple commands can be executed in sequence using the `;` separator:

```mermaid
graph LR
    Input["find name *.pdf; open --last 1; pdf id"] --> Split["split(';')"]
    Split --> Cmd1["find name *.pdf"]
    Split --> Cmd2["open --last 1"]
    Split --> Cmd3["pdf id"]
    
    Cmd1 --> Parse1["parse()"]
    Cmd2 --> Parse2["parse()"]
    Cmd3 --> Parse3["parse()"]
    
    Parse1 --> Exec1["Execute find"]
    Parse2 --> Exec2["Execute open"]
    Parse3 --> Exec3["Execute pdf module"]
```

**Command Chaining Flow**

Command chaining allows complex workflows to be executed atomically, with each command operating on the results of the previous command.

Sources: [viper/core/ui/console.py:290-337]()

## Integration with Core Systems

### Session Integration

The CLI is tightly integrated with Viper's session management system:

```mermaid
graph TB
    CLI["Console"] --> SessionCheck["__sessions__.is_set()"]
    SessionCheck --> CurrentFile["__sessions__.current.file"]
    
    CurrentFile --> FileOperations["File-based commands"]
    FileOperations --> Modules["Analysis modules"]
    FileOperations --> Commands["File commands"]
    
    SessionCheck --> NoSession["No active session"]
    NoSession --> ProjectOperations["Project-level commands"]
    ProjectOperations --> ProjectCommands["projects, notes --project"]
    
    Modules --> AutoStore{"cfg.modules.store_output?"}
    AutoStore -->|Yes| DatabaseStore["Database().add_analysis()"]
```

**CLI Session Integration**

Many commands require an active session with an open file, while others operate at the project level or can work in both contexts.

Sources: [viper/core/ui/console.py:324-329](), [viper/core/session.py]()

### Database and Storage Integration

The CLI automatically integrates with Viper's database and storage systems:

```mermaid
graph LR
    Command["Command execution"] --> DatabaseOps["Database operations"]
    DatabaseOps --> Find["find command"]
    DatabaseOps --> Store["store command"]
    DatabaseOps --> Tags["tags command"]
    DatabaseOps --> Notes["notes command"]
    
    ModuleExec["Module execution"] --> OutputCapture["Capture module.output"]
    OutputCapture --> StoreCheck{"store_output enabled?"}
    StoreCheck -->|Yes| AnalysisStore["Database().add_analysis()"]
    
    AnalysisStore --> SHA256["__sessions__.current.file.sha256"]
    AnalysisStore --> CommandLine["split_command"]
    AnalysisStore --> Results["module.output"]
```

**Database Integration Flow**

The CLI automatically stores analysis results when `cfg.modules.store_output` is enabled, linking them to the current file's SHA256 hash.

Sources: [viper/core/ui/console.py:324-329](), [viper/core/database.py:661-678]()

## Error Handling and User Experience

The CLI implements comprehensive error handling and user guidance:

```mermaid
graph TD
    UserInput["User Input"] --> TryCatch["try/except blocks"]
    
    TryCatch --> KeyboardInt["KeyboardInterrupt"]
    TryCatch --> EOF["EOFError"]
    TryCatch --> SystemExit["SystemExit"]
    TryCatch --> GenericError["Exception"]
    
    KeyboardInt --> Continue["Continue main loop"]
    EOF --> StopConsole["Stop console"]
    SystemExit --> ContinueLoop["Continue (argparse help)"]
    GenericError --> ErrorDisplay["print_error() + traceback"]
    
    ErrorDisplay --> CommandName["Show failing command"]
    ErrorDisplay --> StackTrace["traceback.print_exc()"]
```

**Error Handling Architecture**

The CLI gracefully handles various error conditions while providing informative feedback to users about command failures and system states.

Sources: [viper/core/ui/console.py:332-336](), [viper/core/ui/console.py:256-264]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/known_issues/index.rst](docs/source/known_issues/index.rst)
- [docs/source/usage/web.rst](docs/source/usage/web.rst)
- [viper/common/network.py](viper/common/network.py)

</details>



## Purpose and Scope

The web interface provides a browser-based graphical alternative to Viper's command-line interface, enabling analysts to interact with the malware analysis framework through a modern HTML5 web application. This documentation covers the web interface architecture, configuration, features, and security considerations. For information about the REST API that powers the web interface, see [REST API](#4.3). For command-line usage, see [Command Line Interface](#4.1).

## Architecture Overview

The web interface is built on the Django web framework and integrates directly with Viper's core console system to provide the same functionality available through the CLI.

### Web Interface System Architecture

```mermaid
graph TB
    subgraph "User Access"
        Browser["Web Browser"]
        Users["Security Analysts"]
    end
    
    subgraph "Django Web Framework"
        ViperWeb["viper-web Script"]
        DjangoApp["Django Application"]
        WebAuth["Django Authentication"]
        AdminInterface["Django Admin Interface"]
        StaticFiles["Static Files & Templates"]
    end
    
    subgraph "REST API Layer"
        RESTAPI["Django REST Framework"]
        APIAuth["Token Authentication"]
        Swagger["API Documentation"]
    end
    
    subgraph "Core Integration"
        ConsoleEngine["Console Engine"]
        SessionManager["Session Manager"]
        ProjectSystem["Project System"]
        CommandDispatcher["Command Dispatcher"]
    end
    
    subgraph "Data Layer"
        AdminDB["admin.db (Django)"]
        ProjectDBs["Project Databases"]
        FileStorage["File Storage"]
    end
    
    Users --> Browser
    Browser --> ViperWeb
    ViperWeb --> DjangoApp
    ViperWeb --> RESTAPI
    
    DjangoApp --> WebAuth
    DjangoApp --> AdminInterface
    DjangoApp --> StaticFiles
    
    RESTAPI --> APIAuth
    RESTAPI --> Swagger
    
    DjangoApp --> ConsoleEngine
    RESTAPI --> ConsoleEngine
    
    ConsoleEngine --> SessionManager
    ConsoleEngine --> ProjectSystem
    ConsoleEngine --> CommandDispatcher
    
    WebAuth --> AdminDB
    AdminInterface --> AdminDB
    SessionManager --> ProjectDBs
    CommandDispatcher --> FileStorage
```

Sources: [docs/source/usage/web.rst:1-210]()

### Web Interface Request Flow

```mermaid
sequenceDiagram
    participant Browser
    participant "viper-web"
    participant "Django App"
    participant "REST API"
    participant "Console Engine"
    participant "Project System"
    
    Browser->>+"viper-web": HTTP Request
    "viper-web"->>+"Django App": Route Request
    "Django App"->>+"REST API": API Call
    "REST API"->>+"Console Engine": Execute Command
    "Console Engine"->>+"Project System": Access Data
    "Project System"-->>-"Console Engine": Return Results
    "Console Engine"-->>-"REST API": Command Output
    "REST API"-->>-"Django App": JSON Response
    "Django App"-->>-"viper-web": HTML Response
    "viper-web"-->>-Browser: HTTP Response
```

Sources: [docs/source/usage/web.rst:129-145]()

## Features and Capabilities

The web interface provides comprehensive access to Viper's functionality through a browser-based interface:

| Feature Category | Capabilities |
|-----------------|-------------|
| **Project Management** | Project switching and creation |
| **File Operations** | Multiple file upload, file download, compressed archive extraction |
| **Search & Discovery** | Full search including tags, names, MIME types, notes, and file types |
| **Analysis Tools** | Module execution, hex viewer |
| **Data Management** | Note entry and management |
| **Rule Management** | Add, delete, and modify YARA rules |
| **Tagging System** | Add, delete, and modify tags |

Sources: [docs/source/usage/web.rst:41-52]()

## Configuration and Setup

### Configuration File Settings

The web interface is configured through the `[web]` section in `viper.conf`:

```ini
[web]
host = 0.0.0.0
port = 8080
tls = False
certificate =
key =
admin_username = admin
admin_password = changeme
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `host` | IP address to bind to | `127.0.0.1` |
| `port` | Port number to listen on | `8080` |
| `tls` | Enable HTTPS/TLS | `False` |
| `certificate` | Path to TLS certificate file | Empty |
| `key` | Path to TLS private key file | Empty |
| `admin_username` | Initial admin username | `admin` |
| `admin_password` | Initial admin password | Auto-generated if empty |

Sources: [docs/source/usage/web.rst:54-70]()

### Launching the Web Interface

The web interface is started using the `viper-web` script:

```bash
./viper-web
```

Command-line options for `viper-web`:

| Option | Description |
|--------|-------------|
| `-H HOST, --host HOST` | Bind to specific host address |
| `-p PORT, --port PORT` | Bind to specific port |
| `--tls` | Enable TLS/HTTPS |
| `-c CERTIFICATE, --certificate CERTIFICATE` | Path to certificate file |
| `-k KEY, --key KEY` | Path to private key file |

Example HTTPS configuration:
```bash
./viper-web -H 0.0.0.0 -p 443 --tls --certificate viper.pem --key viper.key
```

Sources: [docs/source/usage/web.rst:71-125]()

## Security Considerations

### Authentication and Access Control

The web interface implements multiple layers of security:

```mermaid
graph TB
    subgraph "Authentication Layers"
        WebLogin["Username/Password Login"]
        TokenAuth["API Token Authentication"]
        DjangoAdmin["Django Admin Interface"]
    end
    
    subgraph "Security Features"
        SessionMgmt["Session Management"]
        CSRF["CSRF Protection"]
        HTTPSSupport["HTTPS/TLS Support"]
    end
    
    subgraph "Access Levels"
        AdminAccess["Administrative Access"]
        UserAccess["User Access"]
        APIAccess["API Access"]
    end
    
    WebLogin --> SessionMgmt
    TokenAuth --> APIAccess
    DjangoAdmin --> AdminAccess
    
    SessionMgmt --> CSRF
    TokenAuth --> HTTPSSupport
    AdminAccess --> UserAccess
```

### Critical Security Warnings

The documentation emphasizes several critical security considerations:

1. **System Access**: Users with web interface access can execute commands on the hosting system
2. **Database Access**: Full access to the Viper sample database is granted
3. **Attack Vectors**: Potential risks include credential theft, brute-force attacks, and authentication bypasses
4. **Production Deployment**: The Django development server is not recommended for production use

Sources: [docs/source/usage/web.rst:14-34]()

## User Management

### Django Admin Interface

User accounts and API tokens are managed through the Django admin interface at `http://127.0.0.1:8080/admin/`.

### Initial Setup Process

When `viper-web` starts for the first time:

1. Django database migrations are applied automatically
2. If no `admin_password` is configured, a random password is generated
3. The admin user is created with the specified or generated password

Example startup output:
```
[+] Applied outstanding migrations
[+] Created "admin" with initial password: T8UcpRTPxW
[*] Starting Web Server on 127.0.0.1:8080
```

### API Token Management

API tokens for programmatic access are managed at `http://127.0.0.1:8080/admin/authtoken/token/`.

Sources: [docs/source/usage/web.rst:184-210]()

## Integration with Core System

### Console Engine Integration

The web interface integrates with Viper's core console system to provide the same functionality as the CLI:

```mermaid
graph LR
    subgraph "Web Interface Layer"
        WebUI["Web UI Forms"]
        APIEndpoints["REST API Endpoints"]
    end
    
    subgraph "Core Console System"
        ConsoleEngine["Console Engine"]
        CommandParser["Command Parser"]
        ModuleSystem["Module System"]
    end
    
    subgraph "Command Categories"
        BuiltinCommands["Built-in Commands<br/>(open, store, find)"]
        AnalysisModules["Analysis Modules<br/>(lief, office, pe)"]
    end
    
    WebUI --> APIEndpoints
    APIEndpoints --> ConsoleEngine
    ConsoleEngine --> CommandParser
    CommandParser --> BuiltinCommands
    CommandParser --> AnalysisModules
    
    BuiltinCommands --> ModuleSystem
    AnalysisModules --> ModuleSystem
```

### REST API Foundation

The web interface is built on top of the REST API, which provides the bridge between the Django web framework and Viper's core functionality. The API is automatically started with `viper-web` and is accessible at `http://127.0.0.1:8080/api/v3/`.

Sources: [docs/source/usage/web.rst:129-145]()

## Known Limitations

### Project System Integration

The API interface has limited awareness of the project system, with most commands executing against the default project rather than allowing full multi-project operations.

### SSL/HTTPS Issues

When using the built-in HTTPS server, SSL errors may occur when accessing the favicon. These errors do not impact functionality but generate log messages.

### Unicode Character Support

Unicode characters in filenames, notes, or tags may cause unhandled exceptions in certain scenarios.

### Production Deployment

The Django development server included with Viper is not suitable for production environments with multiple users or high sample volumes.

Sources: [docs/source/known_issues/index.rst:30-35](), [docs/source/known_issues/index.rst:61-141](), [docs/source/usage/web.rst:189-196]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/known_issues/index.rst](docs/source/known_issues/index.rst)
- [docs/source/usage/web.rst](docs/source/usage/web.rst)
- [viper/common/network.py](viper/common/network.py)

</details>



This document covers Viper's REST API interface, which provides programmatic access to all core Viper functionality through HTTP endpoints. The REST API enables integration with external tools and automation workflows by exposing the same capabilities available through the command-line interface.

For information about the web browser interface, see [Web Interface](#4.2). For details about command-line usage, see [Command Line Interface](#4.1).

## Overview

The Viper REST API is implemented using the Django REST Framework and provides comprehensive access to malware analysis, storage, and management capabilities. The API serves as both a standalone interface for external integrations and as the backend for Viper's web interface.

**Key Features:**
- Token-based authentication
- Full CRUD operations on malware samples
- Module execution capabilities  
- Project management
- Interactive API documentation
- RESTful design with JSON responses

## Architecture

The REST API integrates with Viper's core architecture as shown below:

```mermaid
graph TB
    subgraph "Client Applications"
        CURL["curl/wget<br/>Command Line Tools"]
        SCRIPTS["Python Scripts<br/>Integration Tools"]
        EXTERNAL["External Applications<br/>SIEM, Orchestration"]
    end
    
    subgraph "API Layer"
        DJANGO_REST["Django REST Framework<br/>/api/v3/"]
        AUTH_TOKEN["Token Authentication<br/>Authorization Header"]
        SWAGGER_DOCS["Interactive Docs<br/>/api/v3/docs/"]
        TEST_ENDPOINT["Test Interface<br/>/api/v3/test/"]
    end
    
    subgraph "Core Integration"
        VIPER_WEB["viper-web script<br/>Django Application"]
        CONSOLE_ENGINE["Console Engine<br/>Command Processing"]
        SESSION_MANAGER["Session Manager<br/>__sessions__"]
    end
    
    subgraph "Data Operations"
        PROJECT_ENDPOINTS["/api/v3/project/{name}/"]
        MALWARE_ENDPOINTS["/api/v3/project/{name}/malware/"]
        MODULE_ENDPOINTS["/api/v3/project/{name}/malware/{hash}/analysis/"]
        ADMIN_ENDPOINTS["/api/v3/admin/"]
    end
    
    CURL --> DJANGO_REST
    SCRIPTS --> DJANGO_REST  
    EXTERNAL --> DJANGO_REST
    
    DJANGO_REST --> AUTH_TOKEN
    AUTH_TOKEN --> VIPER_WEB
    VIPER_WEB --> CONSOLE_ENGINE
    CONSOLE_ENGINE --> SESSION_MANAGER
    
    DJANGO_REST --> PROJECT_ENDPOINTS
    DJANGO_REST --> MALWARE_ENDPOINTS
    DJANGO_REST --> MODULE_ENDPOINTS
    DJANGO_REST --> ADMIN_ENDPOINTS
```

Sources: [docs/source/usage/web.rst:126-150]()

## Authentication System

The API uses token-based authentication managed through Django's authentication framework:

```mermaid
graph TD
    subgraph "Authentication Flow"
        CLIENT["API Client"]
        REQUEST["HTTP Request<br/>Authorization: Token {token}"]
        TOKEN_VALIDATION["Django Token Validation"]
        API_ACCESS["API Endpoint Access"]
    end
    
    subgraph "Token Management"
        DJANGO_ADMIN["Django Admin Interface<br/>/admin/authtoken/token/"]
        TOKEN_CREATION["Token Creation/Deletion"]
        USER_MANAGEMENT["User Account Management<br/>/admin/"]
    end
    
    subgraph "Alternative Access"
        USERNAME_PASSWORD["Username/Password Auth<br/>Session-based"]
        TEST_INTERFACE["Unauthenticated Test<br/>/api/v3/test/"]
    end
    
    CLIENT --> REQUEST
    REQUEST --> TOKEN_VALIDATION
    TOKEN_VALIDATION --> API_ACCESS
    
    DJANGO_ADMIN --> TOKEN_CREATION
    TOKEN_CREATION --> REQUEST
    
    USERNAME_PASSWORD --> API_ACCESS
    TEST_INTERFACE --> API_ACCESS
```

Sources: [docs/source/usage/web.rst:147-152](), [docs/source/usage/web.rst:208-209]()

## API Endpoint Structure

The REST API follows a hierarchical structure organized around projects and malware samples:

| Endpoint Pattern | Purpose | Methods |
|------------------|---------|---------|
| `/api/v3/` | API root and version information | GET |
| `/api/v3/docs/` | Interactive API documentation | GET |
| `/api/v3/test/` | Unauthenticated test endpoint | GET |
| `/api/v3/project/{name}/` | Project management | GET, POST, DELETE |
| `/api/v3/project/{name}/malware/` | Sample listing and search | GET |
| `/api/v3/project/{name}/malware/upload/` | File upload | POST |
| `/api/v3/project/{name}/malware/{hash}/` | Sample details | GET, DELETE |
| `/api/v3/project/{name}/malware/{hash}/analysis/` | Module execution | GET, POST |
| `/api/v3/project/{name}/malware/{hash}/note/` | Note management | GET, POST, PUT, DELETE |
| `/api/v3/project/{name}/malware/{hash}/tag/` | Tag management | GET, POST, DELETE |

Sources: [docs/source/usage/web.rst:139-166]()

## Request and Response Formats

### Authentication Header
All authenticated requests must include the authorization header:
```
Authorization: Token 4851aa7772e5a2638d7e3dbe9405d3d4a822815a
```

### File Upload Example
```bash
curl -X POST \
  -H 'Authorization: Token 4851aa7772e5a2638d7e3dbe9405d3d4a822815a' \
  -F "file=@/tmp/file1.txt;type=text/plain;filename=your_file_name.txt" \
  http://127.0.0.1:8080/api/v3/project/default/malware/upload/
```

### Sample Response Structure
```json
[{
    "url": "http://127.0.0.1:8080/api/v3/project/default/malware/24a05ea7.../",
    "links": [
        "http://127.0.0.1:8080/api/v3/project/default/malware/24a05ea7.../analysis/",
        "http://127.0.0.1:8080/api/v3/project/default/malware/24a05ea7.../note/",
        "http://127.0.0.1:8080/api/v3/project/default/malware/24a05ea7.../tag/"
    ],
    "data": {
        "created_at": "2018-02-04 17:56:53.172641",
        "sha256": "24a05ea7cca0b976dd3dea2b436627bd70a303e91a82daa58d104f98eb5b7937",
        "size": 192,
        "sha1": "434656fde3f62bef3ed2d1fe2ac88085fbc17150",
        "md5": "8c15c2e4a48fe98483c7833bf0044fc4",
        "name": "your_file_name.txt",
        "type": "ASCII text",
        "mime": "text/plain"
    }
}]
```

Sources: [docs/source/usage/web.rst:154-182]()

## Configuration and Deployment

### Starting the API Server
The REST API is automatically started with the web interface using the `viper-web` script:

```bash
./viper-web
# API available at: http://127.0.0.1:8080/api/v3/
```

### Configuration Options
API configuration is handled through the `[web]` section in `viper.conf`:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `host` | Bind IP address | `0.0.0.0` or `127.0.0.1` |
| `port` | Bind port | `8080` |
| `tls` | Enable HTTPS | `True`/`False` |
| `certificate` | TLS certificate path | `/path/to/cert.pem` |
| `key` | TLS private key path | `/path/to/key.pem` |

### Command Line Options
```bash
./viper-web [-H HOST] [-p PORT] [--tls] [-c CERTIFICATE] [-k KEY]
```

Sources: [docs/source/usage/web.rst:57-69](), [docs/source/usage/web.rst:93-106]()

## Integration Examples

### Python Integration
```python
import requests

# Authentication setup
headers = {
    'Authorization': 'Token your_token_here'
}

# Upload a file
files = {'file': open('/path/to/malware.exe', 'rb')}
response = requests.post(
    'http://127.0.0.1:8080/api/v3/project/default/malware/upload/',
    headers=headers,
    files=files
)

# Execute analysis module
module_data = {
    'module': 'pe',
    'arguments': '--help'
}
response = requests.post(
    'http://127.0.0.1:8080/api/v3/project/default/malware/{hash}/analysis/',
    headers=headers,
    json=module_data
)
```

### Shell Script Automation
```bash
#!/bin/bash
TOKEN="your_token_here"
API_BASE="http://127.0.0.1:8080/api/v3"

# Upload and analyze multiple files
for file in /samples/*.exe; do
    # Upload file
    response=$(curl -s -X POST \
        -H "Authorization: Token $TOKEN" \
        -F "file=@$file" \
        "$API_BASE/project/default/malware/upload/")
    
    # Extract hash from response
    hash=$(echo $response | jq -r '.[0].data.sha256')
    
    # Run PE analysis
    curl -X POST \
        -H "Authorization: Token $TOKEN" \
        -H "Content-Type: application/json" \
        -d '{"module": "pe", "arguments": ""}' \
        "$API_BASE/project/default/malware/$hash/analysis/"
done
```

Sources: [docs/source/usage/web.rst:154-156]()

## Known Limitations

### Project Awareness
The API has limited project awareness for certain operations. Most commands execute against the default project rather than respecting project-specific contexts in all scenarios.

### Unicode Handling
Unicode characters in filenames, notes, or tags may cause unhandled exceptions in some API endpoints.

### Production Deployment
The built-in Django development server is not recommended for production use. Consider deploying with Apache, Nginx, or uWSGI for production environments.

Sources: [docs/source/known_issues/index.rst:30-34](), [docs/source/known_issues/index.rst:5-8](), [docs/source/usage/web.rst:189-196]()

## Security Considerations

The REST API provides full access to the Viper sample database and can execute system commands. Key security considerations include:

- **Token Management**: API tokens provide full system access and should be treated as sensitive credentials
- **Network Exposure**: Exposing the API to the internet without proper security controls poses significant risks
- **Authentication Bypass**: Vulnerabilities in Viper or Django could lead to authentication bypasses
- **Command Execution**: Authenticated users can execute arbitrary commands through module interfaces

Always use HTTPS in production environments and implement appropriate network-level access controls.

Sources: [docs/source/usage/web.rst:14-33]()

---

# Page: Analysis Modules

# Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
- [tests/modules/test_lief.py](tests/modules/test_lief.py)
- [viper/common/abstracts.py](viper/common/abstracts.py)
- [viper/common/colors.py](viper/common/colors.py)
- [viper/core/ui/cmd/analysis.py](viper/core/ui/cmd/analysis.py)
- [viper/core/ui/cmd/notes.py](viper/core/ui/cmd/notes.py)
- [viper/data/viper.conf.sample](viper/data/viper.conf.sample)
- [viper/data/yara/rats.yara](viper/data/yara/rats.yara)

</details>



This document provides an overview of Viper's analysis module system, covering the plugin architecture, module lifecycle, and core interfaces. Analysis modules are the primary mechanism for extending Viper's analytical capabilities and represent the most actively developed portion of the framework.

For information about specific module categories, see [Binary Analysis Modules](#5.1), [Document Analysis](#5.2), [MISP Integration](#5.3), and [YARA Integration](#5.4). For development guidance on creating modules, see [Creating Modules](#6.2).

## Module System Architecture

Viper's analysis modules are implemented as a dynamic plugin system that separates core framework functionality from analytical capabilities. This architecture allows for extensible analysis features while maintaining a stable core.

### Module vs Command Distinction

```mermaid
graph TB
    subgraph "Core Framework"
        Commands["Built-in Commands<br/>(viper.core.ui.cmd)"]
        CommandBase["Command Class<br/>(viper.common.abstracts.Command)"]
    end
    
    subgraph "Plugin System"
        Modules["Analysis Modules<br/>(modules/ directory)"]
        ModuleBase["Module Class<br/>(viper.common.abstracts.Module)"]
    end
    
    subgraph "System Operations"
        CommandExamples["open, store, find<br/>projects, sessions<br/>notes, tags"]
    end
    
    subgraph "Analysis Operations"
        ModuleExamples["lief, office, pe<br/>yara, email, pdf<br/>virustotal, misp"]
    end
    
    Commands --> CommandBase
    Modules --> ModuleBase
    CommandBase --> CommandExamples
    ModuleBase --> ModuleExamples
    
    CommandExamples -.->|"System Management"| Database[(viper.db)]
    ModuleExamples -.->|"File Analysis"| FileObjects["File Objects<br/>(__sessions__.current.file)"]
```

**Sources:** [viper/common/abstracts.py:26-45](), [viper/common/abstracts.py:46-78](), [docs/source/usage/concepts.rst:99-109]()

### Module Loading and Discovery

```mermaid
graph TD
    StartupA["Viper Startup"]
    PluginLoader["Plugin Loader<br/>(viper.core.plugins)"]
    ModulesGlobal["__modules__ Global<br/>(viper.core.plugins)"]
    
    subgraph "Module Discovery"
        ScanDir["Scan modules/ Directory"]
        LoadPy["Load .py Files"]
        InspectClass["Find Module Classes"]
        ValidateInterface["Validate Module Interface"]
    end
    
    subgraph "Module Requirements"
        InheritsModule["Inherits Module Class"]
        HasCmd["Has 'cmd' Attribute"]
        HasDescription["Has 'description' Attribute"]
        HasRun["Has run() Method"]
    end
    
    subgraph "Available Modules"
        ModuleRegistry["Module Registry<br/>{module_name: {'obj': class, 'path': path}}"]
        UpdateModules["update-modules Command<br/>(Download Community Modules)"]
    end
    
    StartupA --> PluginLoader
    PluginLoader --> ScanDir
    ScanDir --> LoadPy
    LoadPy --> InspectClass
    InspectClass --> ValidateInterface
    
    ValidateInterface --> InheritsModule
    ValidateInterface --> HasCmd
    ValidateInterface --> HasDescription
    ValidateInterface --> HasRun
    
    ValidateInterface --> ModuleRegistry
    ModuleRegistry --> ModulesGlobal
    UpdateModules --> ScanDir
```

**Sources:** [viper/common/abstracts.py:46-78](), [docs/source/installation/index.rst:56-60](), [docs/source/customize/index.rst:12-27]()

## Module Interface and Lifecycle

### Core Module Structure

Analysis modules must inherit from the `Module` base class and implement specific interfaces for integration with Viper's console and session system.

```mermaid
graph TB
    subgraph "Module Base Class"
        ModuleClass["Module<br/>(viper.common.abstracts.Module)"]
        RequiredAttrs["Required Attributes:<br/>cmd, description, run()"]
        OptionalAttrs["Optional Attributes:<br/>authors, output, command_line"]
    end
    
    subgraph "Argument Parsing"
        ArgumentParser["ArgumentParser<br/>(Custom argparse wrapper)"]
        ExceptionHandler["ArgumentErrorCallback<br/>(Exception handling)"]
    end
    
    subgraph "Session Integration"
        SessionAccess["__sessions__.current<br/>(Active file session)"]
        FileObject["File Object<br/>(path, hashes, metadata)"]
        DatabaseAccess["Database()<br/>(Query repository)"]
    end
    
    subgraph "Output System"
        LogMethod["self.log(type, data)<br/>(Structured output)"]
        OutputTypes["Types: info, warning<br/>error, success, table"]
    end
    
    ModuleClass --> RequiredAttrs
    ModuleClass --> OptionalAttrs
    ModuleClass --> ArgumentParser
    ArgumentParser --> ExceptionHandler
    
    ModuleClass --> SessionAccess
    SessionAccess --> FileObject
    ModuleClass --> DatabaseAccess
    ModuleClass --> LogMethod
    LogMethod --> OutputTypes
```

**Sources:** [viper/common/abstracts.py:46-78](), [docs/source/customize/index.rst:137-190](), [docs/source/customize/index.rst:225-262]()

### Module Execution Flow

```mermaid
sequenceDiagram
    participant Console as "Console"
    participant ModuleLoader as "__modules__"
    participant ModuleInstance as "Module Instance"
    participant ArgumentParser as "ArgumentParser"
    participant Session as "__sessions__"
    participant Database as "Database"
    
    Console->>ModuleLoader: Get module by name
    ModuleLoader->>ModuleInstance: Instantiate module class
    Console->>ModuleInstance: set_commandline(args)
    Console->>ModuleInstance: run()
    
    ModuleInstance->>ArgumentParser: parse_args(command_line)
    alt Invalid Arguments
        ArgumentParser->>ModuleInstance: Raise ArgumentErrorCallback
        ModuleInstance->>Console: Log error message
    else Valid Arguments
        ModuleInstance->>Session: Check __sessions__.is_set()
        alt No Session
            ModuleInstance->>Console: Log "No open session"
        else Session Available
            ModuleInstance->>Session: Access current.file
            ModuleInstance->>Database: Query file metadata
            ModuleInstance->>ModuleInstance: Perform analysis
            ModuleInstance->>Console: Log results
        end
    end
```

**Sources:** [viper/common/abstracts.py:73-78](), [viper/common/abstracts.py:57-58](), [docs/source/customize/index.rst:180-190]()

## Module Categories and Distribution

### Built-in vs Community Modules

| **Module Type** | **Location** | **Installation** | **Examples** |
|-----------------|--------------|------------------|--------------|
| Framework Core | `viper/core/` | Automatic | Session management, database operations |
| Community Modules | `~/.viper/modules/` | `update-modules` command | LIEF, Office, PDF, VirusTotal |
| Custom Modules | `~/.viper/modules/` | Manual placement | User-developed analysis tools |

### Analysis Module Categories

```mermaid
graph TB
    subgraph "Binary Analysis"
        LIEF["lief<br/>(ELF, PE, MachO, DEX, OAT, ART, VDEX)"]
        PE["pe<br/>(PE32 specific analysis)"]
        APK["apk<br/>(Android package analysis)"]
    end
    
    subgraph "Document Analysis"
        Office["office<br/>(VBA, metadata extraction)"]
        PDF["pdf<br/>(PDF structure analysis)"]
        Email["email<br/>(Email parsing)"]
    end
    
    subgraph "Detection and Scanning"
        YARA["yara<br/>(Pattern matching)"]
        ClamAV["clamav<br/>(Antivirus scanning)"]
        Triage["triage<br/>(Quick analysis)"]
    end
    
    subgraph "Threat Intelligence"
        VirusTotal["virustotal<br/>(Online scanning)"]
        MISP["misp<br/>(Threat sharing)"]
        URLHaus["urlhaus<br/>(Malicious URL lookup)"]
    end
    
    subgraph "Utility Modules"
        Fuzzy["fuzzy<br/>(Similarity analysis)"]
        Strings["strings<br/>(String extraction)"]
        XOR["xor<br/>(XOR decoding)"]
    end
```

**Sources:** [tests/modules/test_lief.py:18](), [docs/source/installation/index.rst:45-60](), [viper/data/yara/rats.yara:1-1034]()

## Module Configuration and Dependencies

### Configuration Integration

Analysis modules can leverage Viper's configuration system for storing API keys, service URLs, and module-specific settings.

```mermaid
graph LR
    subgraph "Configuration Sources"
        ViperConf["viper.conf<br/>(Main configuration)"]
        EnvVars["Environment Variables"]
        ModuleSection["[module_name] Section"]
    end
    
    subgraph "Configuration Access"
        ConfigObject["Config()<br/>(viper.core.config)"]
        HTTPClient["HTTP Client Settings<br/>(proxy, TLS, auth)"]
        ModuleConfig["cfg.modulename.setting"]
    end
    
    subgraph "Common Patterns"
        APIKeys["API Keys<br/>(VirusTotal, MISP)"]
        ServiceURLs["Service URLs<br/>(Cuckoo, Joe Sandbox)"]
        ProxySettings["Proxy Configuration<br/>(HTTP client)"]
    end
    
    ViperConf --> ConfigObject
    EnvVars --> ConfigObject
    ModuleSection --> ConfigObject
    
    ConfigObject --> HTTPClient
    ConfigObject --> ModuleConfig
    
    ModuleConfig --> APIKeys
    ModuleConfig --> ServiceURLs
    HTTPClient --> ProxySettings
```

**Sources:** [docs/source/customize/index.rst:57-86](), [docs/source/customize/index.rst:89-135](), [viper/data/viper.conf.sample:52-146]()

### Dependency Management

```mermaid
graph TB
    subgraph "System Dependencies"
        SystemPackages["System Packages<br/>(apt-get, yum)"]
        PythonPackages["Python Packages<br/>(pip requirements)"]
    end
    
    subgraph "Optional Dependencies"
        ExifTool["exiftool<br/>(Metadata extraction)"]
        ClamAV["clamav-daemon<br/>(Antivirus scanning)"]
        Tor["tor<br/>(Anonymous downloads)"]
        LibSSL["libssl-dev, libffi-dev<br/>(Cryptographic modules)"]
    end
    
    subgraph "Module Installation"
        UpdateModules["update-modules Command"]
        GitHubRepo["Community Repository<br/>(viper-framework/viper-modules)"]
        ManualInstall["Manual Module Placement<br/>(~/.viper/modules/)"]
    end
    
    SystemPackages --> OptionalDeps["Module-Specific Dependencies"]
    PythonPackages --> OptionalDeps
    OptionalDeps --> ExifTool
    OptionalDeps --> ClamAV
    OptionalDeps --> Tor
    OptionalDeps --> LibSSL
    
    UpdateModules --> GitHubRepo
    GitHubRepo --> ManualInstall
```

**Sources:** [docs/source/installation/index.rst:52-95](), [docs/source/installation/index.rst:56-60](), [docs/source/customize/index.rst:12]()

## Analysis Results and Storage

### Result Management System

```mermaid
graph TB
    subgraph "Analysis Execution"
        ModuleRun["Module.run()"]
        OutputLogging["self.log(type, data)"]
        ResultCapture["Result Capture<br/>(JSON format)"]
    end
    
    subgraph "Storage System"
        Database["SQLite Database<br/>(analysis table)"]
        AnalysisRecord["Analysis Record<br/>(id, cmd_line, results, timestamp)"]
        FileAssociation["File Association<br/>(SHA256 hash)"]
    end
    
    subgraph "Result Retrieval"
        AnalysisCommand["analysis Command<br/>(viper.core.ui.cmd.analysis)"]
        ListResults["analysis -l<br/>(List stored results)"]
        ViewResults["analysis -v ID<br/>(View specific result)"]
        DeleteResults["analysis -d ID<br/>(Delete result)"]
    end
    
    ModuleRun --> OutputLogging
    OutputLogging --> ResultCapture
    ResultCapture --> Database
    Database --> AnalysisRecord
    AnalysisRecord --> FileAssociation
    
    Database --> AnalysisCommand
    AnalysisCommand --> ListResults
    AnalysisCommand --> ViewResults
    AnalysisCommand --> DeleteResults
```

**Sources:** [viper/core/ui/cmd/analysis.py:13-77](), [viper/common/abstracts.py:60-65](), [docs/source/usage/commands.rst:64-119]()

## Module Development Interface

### Creating Custom Modules

```mermaid
graph TB
    subgraph "Development Requirements"
        InheritModule["Inherit from Module"]
        DefineAttributes["Define cmd, description"]
        ImplementRun["Implement run() method"]
    end
    
    subgraph "Optional Features"
        ArgumentParsing["Argument Parsing<br/>(self.parser.add_argument)"]
        SessionValidation["Session Validation<br/>(__sessions__.is_set())"]
        ConfigAccess["Configuration Access<br/>(Config())"]
        DatabaseQueries["Database Queries<br/>(Database())"]
    end
    
    subgraph "Best Practices"
        ErrorHandling["Error Handling<br/>(ArgumentErrorCallback)"]
        StructuredOutput["Structured Output<br/>(self.log with types)"]
        Documentation["Documentation<br/>(authors, help text)"]
    end
    
    InheritModule --> DefineAttributes
    DefineAttributes --> ImplementRun
    
    ImplementRun --> ArgumentParsing
    ImplementRun --> SessionValidation
    ImplementRun --> ConfigAccess
    ImplementRun --> DatabaseQueries
    
    ArgumentParsing --> ErrorHandling
    SessionValidation --> StructuredOutput
    ConfigAccess --> Documentation
```

**Sources:** [docs/source/customize/index.rst:14-56](), [viper/common/abstracts.py:46-78](), [docs/source/customize/index.rst:225-262]()

The analysis module system forms the core of Viper's extensibility, providing a standardized interface for implementing diverse analytical capabilities while maintaining integration with the framework's session, database, and configuration systems.

---

# Page: Binary Analysis Modules

# Binary Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/modules/test_apk.py](tests/modules/test_apk.py)
- [tests/modules/test_clamav.py](tests/modules/test_clamav.py)
- [tests/modules/test_email.py](tests/modules/test_email.py)
- [tests/modules/test_fuzzy.py](tests/modules/test_fuzzy.py)
- [tests/modules/test_lief.py](tests/modules/test_lief.py)
- [tests/modules/test_pe.py](tests/modules/test_pe.py)

</details>



Binary Analysis Modules provide comprehensive analysis capabilities for examining binary file formats within the Viper framework. These modules extract structural information, metadata, and security-relevant details from executable files, libraries, mobile applications, and other binary formats commonly encountered in malware analysis.

For document analysis capabilities (Office documents, PDFs, etc.), see [Document Analysis](#5.2). For YARA-based pattern matching, see [YARA Integration](#5.4).

## Overview

Binary Analysis Modules form a core component of Viper's analysis capabilities, designed to parse and extract information from various binary file formats. These modules operate on files loaded into the current session and provide both automated analysis and interactive exploration capabilities.

```mermaid
graph TB
    subgraph "Session Context"
        FILE["Current File Object<br/>__sessions__.current.file"]
    end
    
    subgraph "Binary Analysis Modules"
        LIEF["lief Module<br/>Multi-format Binary Parser"]
        APK["apk Module<br/>Android Package Analysis"]
        PE["pe Module<br/>PE32 Analysis"]
    end
    
    subgraph "Supported Formats"
        ELF["ELF Binaries<br/>Linux Executables/Libraries"]
        PE_FORMAT["PE/PE32+<br/>Windows Executables"]
        MACHO["Mach-O<br/>macOS Binaries"]
        ANDROID["Android Formats<br/>APK, DEX, OAT, ART"]
        VDEX["VDEX Files<br/>Android Runtime"]
    end
    
    subgraph "Analysis Output"
        METADATA["Binary Metadata<br/>Headers, Sections, Imports"]
        SECURITY["Security Analysis<br/>Signatures, Certificates"]
        STRUCTURE["Structural Info<br/>Segments, Relocations"]
    end
    
    FILE --> LIEF
    FILE --> APK
    FILE --> PE
    
    LIEF --> ELF
    LIEF --> PE_FORMAT
    LIEF --> MACHO
    LIEF --> ANDROID
    LIEF --> VDEX
    
    LIEF --> METADATA
    APK --> SECURITY
    PE --> STRUCTURE
```

**Sources:** [tests/modules/test_lief.py:1-140](), [tests/modules/test_apk.py:1-50](), [tests/modules/test_pe.py:1-50]()

## Core Binary Analysis Modules

### LIEF Module

The `lief` module serves as the primary binary analysis engine, providing comprehensive support for multiple binary formats through the LIEF (Library to Instrument Executable Formats) library. It offers the most extensive binary analysis capabilities in Viper.

#### Supported Binary Formats

| Format | Description | Key Analysis Features |
|--------|-------------|----------------------|
| ELF | Linux/Unix executables and libraries | Segments, sections, symbols, relocations |
| PE/PE32+ | Windows executables and DLLs | Imports, exports, resources, signatures |
| Mach-O | macOS/iOS binaries | Load commands, segments, code signatures |
| DEX | Android Dalvik executables | Class definitions, method signatures |
| OAT | Android runtime optimized files | Compilation metadata, native code |
| ART | Android runtime artifacts | Heap layouts, method pointers |
| VDEX | Android verified DEX files | Verification data, dependencies |

#### Module Interface Structure

```mermaid
graph TD
    subgraph "LIEF Module Command Structure"
        LIEF_CMD["lief <format> <analysis_type>"]
        
        subgraph "Format Types"
            ELF_FMT["elf"]
            PE_FMT["pe"]
            MACHO_FMT["macho"]
            DEX_FMT["dex"]
            OAT_FMT["oat"]
            ART_FMT["art"]
            VDEX_FMT["vdex"]
        end
        
        subgraph "Analysis Types"
            HEADER["--header<br/>File headers"]
            SECTIONS["--sections<br/>Section information"]
            SEGMENTS["--segments<br/>Segment data"]
            IMPORTS["--imports<br/>Import tables"]
            EXPORTS["--exports<br/>Export tables"]
            SYMBOLS["--symbols<br/>Symbol tables"]
            RELOCATIONS["--relocations<br/>Relocation entries"]
            WRITE["--write<br/>Modify and save"]
        end
    end
    
    LIEF_CMD --> ELF_FMT
    LIEF_CMD --> PE_FMT
    LIEF_CMD --> MACHO_FMT
    LIEF_CMD --> DEX_FMT
    LIEF_CMD --> OAT_FMT
    LIEF_CMD --> ART_FMT
    LIEF_CMD --> VDEX_FMT
    
    ELF_FMT --> HEADER
    ELF_FMT --> SECTIONS
    ELF_FMT --> SEGMENTS
    PE_FMT --> IMPORTS
    PE_FMT --> EXPORTS
    MACHO_FMT --> SYMBOLS
```

**Sources:** [tests/modules/test_lief.py:18-43](), [tests/modules/test_lief.py:69-102](), [tests/modules/test_lief.py:114-180]()

#### Key Analysis Capabilities

The LIEF module provides format-specific analysis capabilities:

**ELF Analysis:**
- Header information and file type detection
- Program segments and section mappings
- Dynamic library dependencies and interpreter paths
- Import/export function analysis
- GNU hash tables and symbol resolution

**PE Analysis:**
- DOS and NT headers with compilation timestamps
- Import/export tables and DLL dependencies
- Resource extraction and digital signatures
- Rich headers and compiler detection
- Thread Local Storage (TLS) analysis

**Mach-O Analysis:**
- Load commands and segment structures
- Code signature verification
- UUID extraction and debug information
- Framework dependencies and source versions

**Sources:** [tests/modules/test_lief.py:159-270](), [tests/modules/test_lief.py:295-440](), [tests/modules/test_lief.py:600-650]()

### APK Module

The `apk` module specializes in Android Package (APK) analysis, providing comprehensive inspection of Android applications including metadata extraction, permission analysis, and code decompilation.

```mermaid
graph LR
    subgraph "APK Analysis Workflow"
        APK_FILE["APK File<br/>Android Package"]
        
        subgraph "Analysis Options"
            INFO["-i --info<br/>Package Information"]
            PERMS["-p --permissions<br/>App Permissions"]
            FILES["-f --files<br/>Package Contents"]
            URLS["-u --urls<br/>Embedded URLs"]
            CERTS["-c --certs<br/>Signing Certificates"]
            DUMP["-d --dump<br/>Decompile Code"]
            ALL["-a --all<br/>Complete Analysis"]
        end
        
        subgraph "Extracted Data"
            PKG_INFO["Package Name<br/>Version Info<br/>Target SDK"]
            PERMISSIONS["Permission List<br/>Dangerous Permissions"]
            MANIFEST["AndroidManifest.xml<br/>Activities/Services"]
            SIGNATURES["Certificate Hashes<br/>Signing Key Info"]
            DECOMPILED["Decompiled Java<br/>Smali Code"]
        end
    end
    
    APK_FILE --> INFO
    APK_FILE --> PERMS
    APK_FILE --> FILES
    APK_FILE --> URLS
    APK_FILE --> CERTS
    APK_FILE --> DUMP
    APK_FILE --> ALL
    
    INFO --> PKG_INFO
    PERMS --> PERMISSIONS
    FILES --> MANIFEST
    CERTS --> SIGNATURES
    DUMP --> DECOMPILED
```

**Sources:** [tests/modules/test_apk.py:47-78](), [tests/modules/test_apk.py:92-114](), [tests/modules/test_apk.py:126-140]()

#### APK Analysis Features

The APK module extracts critical security information:

- **Package Information**: Application name, version, target SDK level
- **Permission Analysis**: Requested permissions and security implications
- **Certificate Verification**: Signing certificate SHA1/SHA256 hashes
- **Content Inspection**: Embedded files, resources, and URLs
- **Code Decompilation**: Java source reconstruction from DEX files

**Sources:** [tests/modules/test_apk.py:48-67](), [tests/modules/test_apk.py:80-103]()

### PE Module

The `pe` module provides specialized PE32/PE32+ analysis capabilities, focusing on Windows executable formats with detailed header parsing and security analysis.

#### PE Analysis Commands

| Command | Purpose | Output |
|---------|---------|---------|
| `compiletime` | Extract compilation timestamp | Build date and time |
| `sections` | List PE sections | Section names, sizes, characteristics |
| `security` | Security directory analysis | Authenticode signatures |
| `language` | Detect programming language | Compiler and language hints |
| `resources` | Extract embedded resources | Icons, strings, version info |

**Sources:** [tests/modules/test_pe.py:59-89](), [tests/modules/test_pe.py:91-129]()

## Module Implementation Interface

Binary analysis modules inherit from the base `Module` class and implement standardized interfaces for command-line processing and analysis execution.

```mermaid
graph TB
    subgraph "Module Base Architecture"
        MODULE_BASE["viper.common.abstracts.Module<br/>Base Module Class"]
        
        subgraph "Module Interface"
            PARSER["ArgumentParser<br/>Command Line Processing"]
            RUN_METHOD["run()<br/>Main Execution Method"]
            SET_CMD["set_commandline()<br/>Argument Setting"]
        end
        
        subgraph "Binary Analysis Modules"
            LIEF_MOD["modules.lief<br/>LIEF Analysis Module"]
            APK_MOD["modules.apk<br/>APK Analysis Module"]
            PE_MOD["modules.pe<br/>PE Analysis Module"]
        end
        
        subgraph "Session Integration"
            SESSIONS["__sessions__.current<br/>Current File Context"]
            PLUGINS["__modules__<br/>Plugin Registry"]
        end
    end
    
    MODULE_BASE --> LIEF_MOD
    MODULE_BASE --> APK_MOD
    MODULE_BASE --> PE_MOD
    
    LIEF_MOD --> PARSER
    APK_MOD --> RUN_METHOD
    PE_MOD --> SET_CMD
    
    LIEF_MOD --> SESSIONS
    APK_MOD --> SESSIONS
    PE_MOD --> SESSIONS
    
    PLUGINS --> LIEF_MOD
    PLUGINS --> APK_MOD
    PLUGINS --> PE_MOD
```

**Sources:** [tests/modules/test_lief.py:26-29](), [tests/modules/test_apk.py:26-29](), [tests/modules/test_pe.py:23-26]()

### Module Loading and Registration

Binary analysis modules are automatically discovered and loaded through the plugin system:

```mermaid
graph LR
    subgraph "Module Discovery Process"
        STARTUP["Viper Startup"]
        SCAN["modules/ Directory Scan"]
        REGISTER["Module Registration"]
        AVAILABLE["__modules__ Registry"]
    end
    
    subgraph "Module Access"
        IMPORT["from viper.core.plugins import __modules__"]
        INSTANCE["module_instance = __modules__['lief']['obj']()"]
        EXECUTE["module_instance.run()"]
    end
    
    STARTUP --> SCAN
    SCAN --> REGISTER
    REGISTER --> AVAILABLE
    
    AVAILABLE --> IMPORT
    IMPORT --> INSTANCE
    INSTANCE --> EXECUTE
```

**Sources:** [tests/modules/test_lief.py:18](), [tests/modules/test_apk.py:19](), [tests/modules/test_pe.py:19]()

## Usage Examples

### Basic Binary Analysis

```bash
# Load a binary file into session
viper > open /path/to/binary

# Analyze ELF binary structure
viper > lief elf --header --sections --segments

# Extract PE import table
viper > lief pe --imports --dlls

# Analyze Android APK
viper > apk --info --permissions --certs
```

### Advanced Analysis Workflows

```bash
# Comprehensive binary analysis
viper > lief elf --all

# APK security assessment  
viper > apk --permissions --certs --urls

# PE compilation analysis
viper > pe compiletime
viper > pe language
viper > pe security
```

**Sources:** [tests/modules/test_lief.py:73-79](), [tests/modules/test_apk.py:48-56](), [tests/modules/test_pe.py:62-73]()

---

# Page: Document Analysis

# Document Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/modules/test_office.py](tests/modules/test_office.py)
- [viper/common/utils.py](viper/common/utils.py)

</details>



This section covers Viper's document analysis capabilities, focusing on the analysis of Office documents, email messages, and other document formats. Document analysis modules provide specialized functionality for extracting metadata, embedded objects, macros, and other artifacts from various document types.

For binary analysis capabilities, see [Binary Analysis Modules](#5.1). For MISP integration and threat intelligence workflows, see [MISP Integration](#5.3).

## Overview

Viper's document analysis system provides comprehensive capabilities for analyzing potentially malicious documents commonly used in targeted attacks and malware campaigns. The framework supports multiple document formats and extraction techniques through specialized analysis modules.

```mermaid
graph TB
    subgraph "Document Types"
        OFFICE["Office Documents<br/>(.doc, .docx, .xls, .xlsx, .ppt, .pptx)"]
        EMAIL["Email Messages<br/>(.eml, .msg)"]
        PDF["PDF Documents<br/>(.pdf)"]
        RTF["Rich Text Format<br/>(.rtf)"]
    end
    
    subgraph "Analysis Modules"
        OFFICE_MOD["office<br/>Office Document Parser"]
        EMAIL_MOD["email<br/>Email Message Parser"]
        PDF_MOD["pdf<br/>PDF Document Parser"]
    end
    
    subgraph "Analysis Capabilities"
        METADATA["Metadata Extraction<br/>Author, timestamps, properties"]
        MACROS["Macro Detection<br/>VBA code analysis"]
        EMBEDDED["Embedded Objects<br/>Files, images, executables"]
        STREAMS["Stream Analysis<br/>OLE compound document streams"]
        INDICATORS["IOC Extraction<br/>URLs, IPs, file hashes"]
    end
    
    OFFICE --> OFFICE_MOD
    EMAIL --> EMAIL_MOD
    PDF --> PDF_MOD
    
    OFFICE_MOD --> METADATA
    OFFICE_MOD --> MACROS
    OFFICE_MOD --> EMBEDDED
    OFFICE_MOD --> STREAMS
    
    EMAIL_MOD --> METADATA
    EMAIL_MOD --> EMBEDDED
    EMAIL_MOD --> INDICATORS
    
    PDF_MOD --> METADATA
    PDF_MOD --> EMBEDDED
    PDF_MOD --> INDICATORS
```

Sources: [tests/modules/test_office.py:1-128]()

## Office Document Analysis

The `office` module provides comprehensive analysis capabilities for Microsoft Office documents, including legacy (.doc, .xls, .ppt) and modern (.docx, .xlsx, .pptx) formats. This module is essential for analyzing weaponized documents commonly used in spear-phishing campaigns.

### Module Architecture

```mermaid
graph TB
    subgraph "Office Module Structure"
        OFFICE_CLASS["office<br/>Module Class"]
        PARSER["ArgumentParser<br/>Command line parsing"]
        RUN_METHOD["run()<br/>Main execution method"]
    end
    
    subgraph "Analysis Functions"
        META_FUNC["-m, --meta<br/>Metadata extraction"]
        OLEID_FUNC["-o, --oleid<br/>OLE identifier analysis"]
        STREAMS_FUNC["-s, --streams<br/>Stream enumeration"]
        VBA_FUNC["-v, --vba<br/>VBA macro analysis"]
        EXPORT_FUNC["-e, --export<br/>Object extraction"]
        CODE_FUNC["-c, --code<br/>Code extraction"]
    end
    
    subgraph "External Dependencies"
        OLETOOLS["oletools<br/>OLE document parsing"]
        OLEFILE["olefile<br/>OLE file handling"]
        MAGIC["python-magic<br/>File type detection"]
    end
    
    OFFICE_CLASS --> PARSER
    PARSER --> RUN_METHOD
    
    RUN_METHOD --> META_FUNC
    RUN_METHOD --> OLEID_FUNC
    RUN_METHOD --> STREAMS_FUNC
    RUN_METHOD --> VBA_FUNC
    RUN_METHOD --> EXPORT_FUNC
    RUN_METHOD --> CODE_FUNC
    
    META_FUNC --> OLETOOLS
    OLEID_FUNC --> OLETOOLS
    STREAMS_FUNC --> OLEFILE
    VBA_FUNC --> OLETOOLS
    
    OLETOOLS --> MAGIC
    OLEFILE --> MAGIC
```

Sources: [tests/modules/test_office.py:17-128]()

### Metadata Extraction

The office module extracts comprehensive metadata from Office documents, providing insights into document creation, modification history, and authorship information.

| Metadata Field | Description | Example |
|----------------|-------------|---------|
| `comments` | Document comments | Document review notes |
| `create_time` | Creation timestamp | 2017-03-08 16:00:00 |
| `last_saved_time` | Last modification | 2017-04-09 19:03:00 |
| `author` | Document author | User name |
| `company` | Organization | Company name |
| `title` | Document title | Document subject |

The metadata extraction functionality is accessed using the `-m` or `--meta` flag and provides structured output for analysis and correlation.

Sources: [tests/modules/test_office.py:57-68]()

### Macro Analysis

VBA macro detection and analysis is a critical capability for identifying potentially malicious Office documents. The module provides multiple levels of macro analysis:

```mermaid
graph LR
    subgraph "Macro Detection Flow"
        OLEID["OLE Identifier<br/>-o flag"]
        VBA_EXTRACT["VBA Extraction<br/>-v flag"]
        CODE_EXPORT["Code Export<br/>-c flag"]
    end
    
    subgraph "Analysis Results"
        MACRO_PRESENT["Macros: True/False"]
        VBA_CODE["Raw VBA Code"]
        SUSPICIOUS_CALLS["Suspicious API Calls"]
        EXPORTED_FILES["Exported Code Files"]
    end
    
    OLEID --> MACRO_PRESENT
    VBA_EXTRACT --> VBA_CODE
    VBA_EXTRACT --> SUSPICIOUS_CALLS
    CODE_EXPORT --> EXPORTED_FILES
```

The macro analysis can identify:
- Presence of VBA macros (`Macros | True`)
- Suspicious function calls and API usage
- Obfuscated code patterns
- Auto-execution methods (`Workbook_Open`, etc.)

Sources: [tests/modules/test_office.py:70-78](), [tests/modules/test_office.py:91-103](), [tests/modules/test_office.py:118-128]()

### Stream Analysis

OLE compound documents contain multiple streams that can hide embedded objects, executables, or other malicious content. The stream analysis functionality provides detailed inspection of document structure:

```mermaid
graph TB
    subgraph "OLE Document Structure"
        ROOT["Root Entry"]
        MACROS_STREAM["Macros Stream<br/>Contains VBA code"]
        OBJECT_POOL["ObjectPool<br/>Embedded objects"]
        WORDDOC["WordDocument<br/>Main content"]
        SUMMARY["SummaryInformation<br/>Metadata"]
    end
    
    subgraph "Stream Analysis Output"
        STREAM_LIST["Stream Enumeration<br/>Names, sizes, timestamps"]
        STREAM_CONTENT["Stream Content<br/>Hex dump, strings"]
        EMBEDDED_DETECTION["Embedded Object Detection"]
    end
    
    ROOT --> MACROS_STREAM
    ROOT --> OBJECT_POOL
    ROOT --> WORDDOC
    ROOT --> SUMMARY
    
    MACROS_STREAM --> STREAM_LIST
    OBJECT_POOL --> EMBEDDED_DETECTION
    WORDDOC --> STREAM_CONTENT
```

Stream analysis output includes timestamps and size information for forensic analysis: `Macros/kfjtir ... 2017-04-09 19:03:45.905000 | 2017-04-09 19:03:45.920000`

Sources: [tests/modules/test_office.py:80-89]()

### Object Extraction

The office module can extract embedded objects and files from Office documents, which is crucial for identifying dropped executables or secondary payloads:

- **Export functionality** (`-e` flag): Extracts all embedded objects to a specified directory
- **Selective extraction**: Targets specific object types or streams
- **Preservation of metadata**: Maintains original timestamps and properties

The extraction process creates organized output directories containing all recoverable embedded content, enabling further analysis of extracted components.

Sources: [tests/modules/test_office.py:105-116]()

## Document Processing Workflow

The document analysis workflow integrates with Viper's core session management and storage systems to provide comprehensive analysis capabilities:

```mermaid
graph TD
    subgraph "Session Context"
        CURRENT_SESSION["__sessions__.current<br/>Active file session"]
        FILE_OBJECT["File Object<br/>Document metadata"]
    end
    
    subgraph "Module Execution"
        MODULE_LOAD["Module Loading<br/>__modules__['office']"]
        COMMANDLINE_PARSE["Command Line Parsing<br/>set_commandline()"]
        RUN_ANALYSIS["Analysis Execution<br/>run() method"]
    end
    
    subgraph "Analysis Output"
        CONSOLE_OUTPUT["Console Output<br/>Formatted results"]
        FILE_EXTRACTION["File Extraction<br/>Embedded objects"]
        METADATA_STORAGE["Metadata Storage<br/>Database persistence"]
    end
    
    subgraph "Utility Functions"
        GET_TYPE["get_type()<br/>File type detection"]
        STRING_CLEAN["string_clean()<br/>Text sanitization"]
        HEXDUMP["hexdump()<br/>Binary display"]
    end
    
    CURRENT_SESSION --> MODULE_LOAD
    FILE_OBJECT --> MODULE_LOAD
    
    MODULE_LOAD --> COMMANDLINE_PARSE
    COMMANDLINE_PARSE --> RUN_ANALYSIS
    
    RUN_ANALYSIS --> CONSOLE_OUTPUT
    RUN_ANALYSIS --> FILE_EXTRACTION
    RUN_ANALYSIS --> METADATA_STORAGE
    
    RUN_ANALYSIS --> GET_TYPE
    RUN_ANALYSIS --> STRING_CLEAN
    RUN_ANALYSIS --> HEXDUMP
```

Sources: [tests/modules/test_office.py:14-16](), [viper/common/utils.py:19-35](), [viper/common/utils.py:44-50](), [viper/common/utils.py:68-83]()

## Integration with Core Framework

Document analysis modules integrate seamlessly with Viper's plugin architecture and core systems:

### Module Interface Implementation

All document analysis modules inherit from the base `Module` class and implement the standard plugin interface:

- **Initialization**: Module registration and setup
- **Argument parsing**: Command-line interface definition  
- **Execution**: Analysis logic implementation
- **Output formatting**: Results presentation

### Error Handling

The framework provides consistent error handling through the `ArgumentErrorCallback` mechanism, ensuring proper user feedback and system stability during analysis operations.

### File Type Detection

Document analysis leverages Viper's file type detection utilities to automatically identify document formats and select appropriate analysis modules. The `get_type()` function uses the `magic` library to provide reliable file format identification.

Sources: [tests/modules/test_office.py:11-12](), [tests/modules/test_office.py:21-24](), [tests/modules/test_office.py:26-30](), [viper/common/utils.py:19-35]()

---

# Page: MISP Integration

# MISP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [viper/common/objects.py](viper/common/objects.py)
- [viper/common/out.py](viper/common/out.py)
- [viper/core/session.py](viper/core/session.py)

</details>



MISP (Malware Information Sharing Platform) integration in Viper allows analysts to work with threat intelligence data from MISP instances. This document covers the MISP event handling capabilities, session management for MISP events, and data extraction workflows within the Viper framework.

For information about other analysis modules, see [Analysis Modules](#5). For details about the session management system in general, see [Session Management](#3.2).

## MISP Event Objects

Viper provides a `MispEvent` wrapper class that encapsulates PyMISP's `MISPEvent` functionality and adds Viper-specific capabilities for threat intelligence analysis.

### MispEvent Class Structure

```mermaid
graph TB
    subgraph "MISP Integration Layer"
        MispEvent["MispEvent"]
        PyMISPEvent["PyMISP.MISPEvent"]
    end
    
    subgraph "Session Management"
        Session["Session"]
        Sessions["Sessions"]
    end
    
    subgraph "Data Extraction Methods"
        GetIPs["get_all_ips()"]
        GetDomains["get_all_domains()"]
        GetURLs["get_all_urls()"]
        GetHashes["get_all_hashes()"]
    end
    
    subgraph "Mode Management"
        Online["online()"]
        Offline["offline()"]
        OfflineFlag["off (boolean)"]
    end
    
    MispEvent --> PyMISPEvent
    Session --> MispEvent
    Sessions --> Session
    
    MispEvent --> GetIPs
    MispEvent --> GetDomains
    MispEvent --> GetURLs
    MispEvent --> GetHashes
    
    MispEvent --> Online
    MispEvent --> Offline
    MispEvent --> OfflineFlag
```

The `MispEvent` class serves as an adapter between Viper's session system and PyMISP's event handling, providing simplified data extraction methods and offline/online mode management.

Sources: [viper/common/objects.py:43-89](), [viper/core/session.py:21-22]()

### Event Initialization and Loading

The `MispEvent` class supports multiple initialization patterns:

| Initialization Method | Description | Code Reference |
|----------------------|-------------|----------------|
| From PyMISP Event | Direct wrapping of existing MISPEvent object | [viper/common/objects.py:45-46]() |
| From File Path | Load event from JSON file on disk | [viper/common/objects.py:49-50]() |
| From Event Data | Load event from raw event data | [viper/common/objects.py:51-52]() |

```mermaid
graph LR
    subgraph "Event Sources"
        PyMISPEventObj["PyMISP.MISPEvent Object"]
        JSONFile["JSON File Path"]
        EventData["Raw Event Data"]
    end
    
    subgraph "MispEvent Constructor"
        Constructor["MispEvent.__init__()"]
        EventAttr["self.event"]
        OfflineAttr["self.off"]
        DumpFile["self.current_dump_file"]
    end
    
    PyMISPEventObj --> Constructor
    JSONFile --> Constructor
    EventData --> Constructor
    
    Constructor --> EventAttr
    Constructor --> OfflineAttr
    Constructor --> DumpFile
```

Sources: [viper/common/objects.py:44-57]()

## Session Integration

MISP events integrate with Viper's session management system, allowing analysts to work with both files and MISP events within the same analytical context.

### Session State Management

```mermaid
graph TB
    subgraph "Session States"
        NoSession["No Active Session"]
        FileSession["File-Only Session"]
        MISPSession["MISP-Only Session"]
        CombinedSession["Combined File+MISP Session"]
    end
    
    subgraph "State Checks"
        IsSet["Sessions.is_set()"]
        IsAttachedFile["Sessions.is_attached_file()"]
        IsAttachedMISP["Sessions.is_attached_misp()"]
    end
    
    subgraph "Session Operations"
        NewSession["Sessions.new()"]
        Switch["Sessions.switch()"]
        Close["Sessions.close()"]
    end
    
    NoSession --> IsSet
    FileSession --> IsAttachedFile
    MISPSession --> IsAttachedMISP
    CombinedSession --> IsAttachedFile
    CombinedSession --> IsAttachedMISP
    
    NewSession --> FileSession
    NewSession --> MISPSession
    NewSession --> CombinedSession
```

The session system supports several attachment states and provides validation methods to ensure operations are performed in the correct context.

Sources: [viper/core/session.py:32-52](), [viper/core/session.py:68-128]()

### MISP Event Session Creation

When creating a new session with a MISP event, the system handles several scenarios:

| Scenario | Behavior | Code Reference |
|----------|----------|----------------|
| New MISP event | Creates fresh session with MISP event | [viper/core/session.py:106-107]() |
| Existing file session | Preserves current file in new MISP session | [viper/core/session.py:99-100]() |
| Event refresh | Updates existing session with same event ID | [viper/core/session.py:102-108]() |
| Local event | Creates session for offline/local MISP event | [viper/core/session.py:109-110]() |

Sources: [viper/core/session.py:98-112]()

## Data Extraction Methods

The `MispEvent` class provides specialized methods for extracting different types of indicators from MISP events.

### Indicator Extraction Workflow

```mermaid
graph TB
    subgraph "MISP Event Attributes"
        EventAttrs["event.attributes"]
    end
    
    subgraph "Extraction Methods"
        GetIPs["get_all_ips()"]
        GetDomains["get_all_domains()"]
        GetURLs["get_all_urls()"]
        GetHashes["get_all_hashes()"]
    end
    
    subgraph "Attribute Types"
        IPTypes["'ip-dst', 'ip-src'"]
        DomainTypes["'domain', 'hostname'"]
        URLTypes["'url'"]
        HashTypes["'md5', 'sha1', 'sha256'"]
        FileHashTypes["'filename|md5', 'filename|sha1', 'filename|sha256'"]
        SampleTypes["'malware-sample'"]
    end
    
    subgraph "Output"
        IPList["List of IP addresses"]
        DomainList["List of domains"]
        URLList["List of URLs"]
        HashLists["event_hashes, sample_hashes"]
    end
    
    EventAttrs --> GetIPs
    EventAttrs --> GetDomains
    EventAttrs --> GetURLs
    EventAttrs --> GetHashes
    
    GetIPs --> IPTypes
    GetDomains --> DomainTypes
    GetURLs --> URLTypes
    GetHashes --> HashTypes
    GetHashes --> FileHashTypes
    GetHashes --> SampleTypes
    
    GetIPs --> IPList
    GetDomains --> DomainList
    GetURLs --> URLList
    GetHashes --> HashLists
```

Sources: [viper/common/objects.py:65-88]()

### Hash Extraction Logic

The hash extraction method (`get_all_hashes()`) implements sophisticated logic to separate event hashes from malware sample hashes:

| Hash Type | Processing Logic | Result Category |
|-----------|------------------|-----------------|
| `md5`, `sha1`, `sha256` | Direct value extraction | `event_hashes` |
| `filename\|md5`, `filename\|sha1`, `filename\|sha256` | Split on pipe, take second part | `event_hashes` |
| `malware-sample` | Split on pipe, take second part | `sample_hashes` |

This separation allows analysts to distinguish between general event indicators and specific malware samples within the same MISP event.

Sources: [viper/common/objects.py:74-88]()

## Online and Offline Mode Management

MISP events in Viper support both online and offline analysis modes, allowing analysts to work with cached event data or live MISP instance data.

### Mode Management Methods

```mermaid
graph LR
    subgraph "Mode Control"
        OfflineMode["offline()"]
        OnlineMode["online()"]
        ModeFlag["self.off"]
    end
    
    subgraph "Initialization"
        Constructor["__init__(event, offline=False)"]
        DefaultMode["Default: Online Mode"]
    end
    
    subgraph "Usage Context"
        CachedAnalysis["Cached/Archived Analysis"]
        LiveAnalysis["Live MISP Instance Analysis"]
    end
    
    Constructor --> DefaultMode
    Constructor --> ModeFlag
    
    OfflineMode --> ModeFlag
    OnlineMode --> ModeFlag
    
    ModeFlag --> CachedAnalysis
    ModeFlag --> LiveAnalysis
```

The offline mode flag controls whether the MISP event should be treated as a cached/archived event or as a live event that may receive updates from the MISP instance.

Sources: [viper/common/objects.py:53](), [viper/common/objects.py:59-63]()

## Integration Architecture

The MISP integration fits into Viper's overall architecture as part of the external integration layer, working alongside the core session and object management systems.

```mermaid
graph TB
    subgraph "External Integration Layer"
        MISPIntegration["MISP Integration"]
        PyMISPDep["PyMISP Dependency"]
    end
    
    subgraph "Core Object Layer"
        MispEvent["MispEvent Class"]
        FileObj["File Class"]
        ObjectsModule["viper.common.objects"]
    end
    
    subgraph "Session Management Layer"
        Session["Session Class"]
        Sessions["Sessions Class"]
        SessionModule["viper.core.session"]
    end
    
    subgraph "Command Interface Layer"
        MISPCommands["MISP-related Commands"]
        ConsoleInterface["Console Interface"]
    end
    
    MISPIntegration --> PyMISPDep
    MISPIntegration --> MispEvent
    
    ObjectsModule --> MispEvent
    ObjectsModule --> FileObj
    
    SessionModule --> Session
    SessionModule --> Sessions
    Session --> MispEvent
    Session --> FileObj
    
    MISPCommands --> Sessions
    ConsoleInterface --> MISPCommands
```

The integration maintains clear separation of concerns, with the `MispEvent` class handling MISP-specific operations while the session system manages the analytical context and state.

Sources: [viper/common/objects.py:28-31](), [viper/common/objects.py:43-89](), [viper/core/session.py:21-22](), [viper/core/session.py:32-41]()

---

# Page: YARA Integration

# YARA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [viper/data/peid/UserDB.TXT](viper/data/peid/UserDB.TXT)
- [viper/data/yara/embedded.yara](viper/data/yara/embedded.yara)
- [viper/data/yara/vmdetect.yara](viper/data/yara/vmdetect.yara)

</details>



This document covers Viper's integration with YARA (Yet Another Recursive Acronym), a pattern matching engine designed for malware research. This page focuses on how YARA rules are managed, executed, and integrated within Viper's analysis framework.

For general information about analysis modules, see [Analysis Modules](#5). For binary analysis capabilities, see [Binary Analysis Modules](#5.1).

## Overview

YARA integration in Viper provides pattern matching capabilities for malware identification and classification. The integration includes built-in rule sets, a dedicated scanning module, and rule management capabilities within Viper's project-based architecture.

## YARA Architecture in Viper

YARA integration operates as both a core component and an analysis module within Viper's plugin architecture:

```mermaid
graph TB
    subgraph "YARA Integration Points"
        YARASCAN_MODULE["yarascan Module<br/>Analysis Module"]
        BUILTIN_RULES["Built-in Rules<br/>viper/data/yara/"]
        CUSTOM_RULES["Custom Rules<br/>Project-specific"]
    end
    
    subgraph "Core Integration"
        PLUGIN_LOADER["Plugin Loader<br/>Module Discovery"]
        SESSION_MGR["Session Manager<br/>__sessions__"]
        FILE_OBJ["File Object<br/>Current Session"]
    end
    
    subgraph "Rule Storage"
        EMBEDDED_RULES["embedded.yara<br/>Embedded File Detection"]
        VMDETECT_RULES["vmdetect.yara<br/>VM Detection"]
        PROJECT_RULES["Project Rules<br/>User-defined"]
    end
    
    subgraph "Execution Context"
        MODULE_ENGINE["Module Engine<br/>run() execution"]
        YARA_ENGINE["YARA Engine<br/>Pattern Matching"]
        RESULTS["Match Results<br/>Rule Hits"]
    end
    
    PLUGIN_LOADER --> YARASCAN_MODULE
    SESSION_MGR --> FILE_OBJ
    YARASCAN_MODULE --> MODULE_ENGINE
    
    MODULE_ENGINE --> YARA_ENGINE
    YARA_ENGINE --> BUILTIN_RULES
    YARA_ENGINE --> CUSTOM_RULES
    
    BUILTIN_RULES --> EMBEDDED_RULES
    BUILTIN_RULES --> VMDETECT_RULES
    CUSTOM_RULES --> PROJECT_RULES
    
    YARA_ENGINE --> RESULTS
    FILE_OBJ --> YARA_ENGINE
```

Sources: [viper/data/yara/embedded.yara:1-56](), [viper/data/yara/vmdetect.yara:1-81]()

## Built-in YARA Rules

Viper includes a collection of built-in YARA rules for common malware analysis scenarios. These rules are stored in the framework's data directory and automatically available to all projects.

### Embedded File Detection Rules

The embedded file detection rules identify files that contain other embedded executables or suspicious content:

| Rule Name | Purpose | Key Patterns |
|-----------|---------|-------------|
| `embedded_macho` | Detects embedded Mach-O files | Magic bytes: `ca fe ba be`, `ce fa ed fe`, `fe ed fa ce` |
| `embedded_pe` | Detects embedded PE32 files | "PE32" string, "This program" string, MZ header |
| `embedded_win_api` | Detects Win32 API names in non-Windows executables | API function names like CreateFileA, GetProcAddress |

### Virtual Machine Detection Rules

The VM detection rules identify potential anti-analysis techniques:

| Category | Detection Target | Example Patterns |
|----------|-----------------|------------------|
| Binary Tricks | VM detection opcodes | VMware magic bytes, VirtualPC instructions |
| Driver Names | VM-specific drivers | `vmx86.sys`, `VBoxGuest`, `xenevtchn` |
| Service Names | VM services | `VBoxService`, `vmtools`, `xensvc` |
| MAC Addresses | VM network adapters | `00:05:69`, `08:00:27`, `00:50:56` |

Sources: [viper/data/yara/embedded.yara:3-55](), [viper/data/yara/vmdetect.yara:3-80]()

## YARA Module Integration

The YARA scanning functionality is implemented as an analysis module within Viper's plugin architecture:

```mermaid
graph LR
    subgraph "Module Execution Flow"
        USER_CMD["User Command<br/>'yarascan'"]
        CMD_PARSER["Command Parser<br/>Module Detection"]
        MODULE_LOADER["Module Loader<br/>yarascan module"]
    end
    
    subgraph "YARA Module Components"
        MODULE_CLASS["YaraScan Class<br/>Module Implementation"]
        ARGS_PARSER["Argument Parser<br/>Command Line Options"]
        RULE_LOADER["Rule Loader<br/>Rule Compilation"]
    end
    
    subgraph "Scanning Process"
        FILE_ACCESS["File Access<br/>Session File Object"]
        YARA_SCAN["YARA Scanner<br/>Pattern Matching"]
        RESULT_PROCESSOR["Result Processor<br/>Match Formatting"]
    end
    
    subgraph "Output Generation"
        MATCH_RESULTS["Match Results<br/>Rule Hits"]
        FORMATTED_OUTPUT["Formatted Output<br/>Console Display"]
        SESSION_STORAGE["Session Storage<br/>Result Persistence"]
    end
    
    USER_CMD --> CMD_PARSER
    CMD_PARSER --> MODULE_LOADER
    MODULE_LOADER --> MODULE_CLASS
    
    MODULE_CLASS --> ARGS_PARSER
    MODULE_CLASS --> RULE_LOADER
    MODULE_CLASS --> FILE_ACCESS
    
    RULE_LOADER --> YARA_SCAN
    FILE_ACCESS --> YARA_SCAN
    YARA_SCAN --> RESULT_PROCESSOR
    
    RESULT_PROCESSOR --> MATCH_RESULTS
    MATCH_RESULTS --> FORMATTED_OUTPUT
    MATCH_RESULTS --> SESSION_STORAGE
```

Sources: Based on plugin architecture patterns from overall system diagrams

## Rule Management and Custom Rules

YARA rule management operates within Viper's project-based isolation system, allowing different projects to maintain separate rule sets while sharing built-in rules.

### Rule Loading Hierarchy

```mermaid
graph TD
    subgraph "Rule Loading Process"
        SCAN_REQUEST["Scan Request<br/>yarascan execution"]
        RULE_DISCOVERY["Rule Discovery<br/>Path Resolution"]
        RULE_COMPILATION["Rule Compilation<br/>YARA compile()"]
    end
    
    subgraph "Rule Sources"
        BUILTIN_PATH["Built-in Rules<br/>viper/data/yara/"]
        PROJECT_PATH["Project Rules<br/>~/.viper/projects/*/"]
        CUSTOM_PATH["Custom Path<br/>User-specified"]
    end
    
    subgraph "Rule Files"
        EMBEDDED_YAR["embedded.yara<br/>Embedded file detection"]
        VMDETECT_YAR["vmdetect.yara<br/>VM detection"]
        USER_RULES["*.yara<br/>Custom rules"]
    end
    
    subgraph "Compilation Result"
        COMPILED_RULES["Compiled Rules<br/>YARA rule object"]
        ERROR_HANDLING["Error Handling<br/>Syntax validation"]
    end
    
    SCAN_REQUEST --> RULE_DISCOVERY
    RULE_DISCOVERY --> BUILTIN_PATH
    RULE_DISCOVERY --> PROJECT_PATH
    RULE_DISCOVERY --> CUSTOM_PATH
    
    BUILTIN_PATH --> EMBEDDED_YAR
    BUILTIN_PATH --> VMDETECT_YAR
    PROJECT_PATH --> USER_RULES
    CUSTOM_PATH --> USER_RULES
    
    EMBEDDED_YAR --> RULE_COMPILATION
    VMDETECT_YAR --> RULE_COMPILATION
    USER_RULES --> RULE_COMPILATION
    
    RULE_COMPILATION --> COMPILED_RULES
    RULE_COMPILATION --> ERROR_HANDLING
```

Sources: [viper/data/yara/embedded.yara:1](), [viper/data/yara/vmdetect.yara:1]()

## Session Integration

YARA scanning integrates with Viper's session management system to provide context-aware analysis:

### Session-based Scanning

| Integration Point | Functionality | Implementation |
|------------------|---------------|----------------|
| File Object Access | Scans currently opened file | Uses `__sessions__.current.file` |
| Project Context | Applies project-specific rules | Loads rules from project directory |
| Result Storage | Persists scan results | Integrates with session history |
| Multi-format Support | Handles various file types | Works with any file in session |

### Configuration and Customization

YARA integration supports various configuration options for rule management and scanning behavior:

- **Rule Path Configuration**: Custom paths for rule directories
- **Recursive Scanning**: Directory traversal for rule discovery  
- **Rule Filtering**: Selective rule loading based on categories
- **Output Formatting**: Customizable result display options
- **Performance Tuning**: Timeout and memory limit settings

Sources: Based on plugin architecture and session management patterns from system diagrams

## Integration with Analysis Workflow

YARA scanning fits into Viper's broader analysis workflow as both a standalone tool and a component of comprehensive malware analysis:

1. **Initial Triage**: Quick pattern matching for known malware families
2. **Behavioral Analysis**: VM detection and evasion technique identification  
3. **Embedded Content**: Discovery of hidden or packed executables
4. **Classification**: Rule-based malware family assignment
5. **Reporting**: Integration with analysis results and MISP events

The YARA integration leverages Viper's modular architecture to provide flexible, project-aware pattern matching capabilities while maintaining the framework's core principles of data isolation and extensibility.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [setup.py](setup.py)
- [tox.ini](tox.ini)
- [viper/common/abstracts.py](viper/common/abstracts.py)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)

</details>



This guide provides comprehensive information for developers who want to contribute to the Viper framework or extend it with custom functionality. It covers the development environment setup, architectural patterns, plugin development, testing procedures, and contribution workflows.

For information about using Viper's existing analysis capabilities, see [Analysis Modules](#5). For details about the core architecture from a user perspective, see [Core Architecture](#3).

## Development Architecture Overview

Viper follows a modular architecture designed for extensibility. The framework distinguishes between two types of plugins: **Commands** (system operations) and **Modules** (analysis tools), both discovered automatically through filesystem scanning.

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_SETUP["Development Setup"]
        GIT_REPO["viper-framework/viper<br/>GitHub Repository"]
        LOCAL_DEV["Local Development<br/>pip install -e ."]
        VIPER_MODULES["viper-framework/viper-modules<br/>Community Modules"]
    end
    
    subgraph "Plugin Development"
        ABSTRACT_BASE["viper/common/abstracts.py<br/>Command & Module Classes"]
        CMD_DEV["Command Development<br/>viper/core/ui/cmd/"]
        MOD_DEV["Module Development<br/>~/.viper/modules/"]
        PLUGIN_LOADER["viper/core/plugins.py<br/>load_commands() & load_modules()"]
    end
    
    subgraph "Testing & CI"
        TOX_CONFIG["tox.ini<br/>Multi-Python Testing"]
        TRAVIS_CI[".travis.yml<br/>Travis CI Configuration"]
        PYTEST["pytest<br/>Test Framework"]
        PEP8["flake8<br/>Code Style"]
    end
    
    subgraph "Distribution"
        SETUP_PY["setup.py<br/>Package Configuration"]
        VERSION_PY["viper/common/version.py<br/>Version Management"]
        PYPI["PyPI Distribution<br/>viper-framework"]
    end
    
    DEV_SETUP --> GIT_REPO
    GIT_REPO --> LOCAL_DEV
    DEV_SETUP --> VIPER_MODULES
    
    LOCAL_DEV --> ABSTRACT_BASE
    ABSTRACT_BASE --> CMD_DEV
    ABSTRACT_BASE --> MOD_DEV
    CMD_DEV --> PLUGIN_LOADER
    MOD_DEV --> PLUGIN_LOADER
    
    LOCAL_DEV --> TOX_CONFIG
    TOX_CONFIG --> TRAVIS_CI
    TOX_CONFIG --> PYTEST
    TOX_CONFIG --> PEP8
    
    GIT_REPO --> SETUP_PY
    SETUP_PY --> VERSION_PY
    SETUP_PY --> PYPI
```

**Sources:** [setup.py:1-86](), [.travis.yml:1-37](), [tox.ini:1-68](), [viper/common/abstracts.py:1-113](), [viper/core/plugins.py:1-91]()

## Plugin System Architecture

Viper's extensibility is built around two distinct plugin types, each with specific responsibilities and loading mechanisms:

```mermaid
graph TD
    subgraph "Plugin Discovery Process"
        STARTUP["System Startup<br/>viper/core/ui/main.py"]
        LOAD_COMMANDS["load_commands()<br/>viper/core/plugins.py:19"]
        LOAD_MODULES["load_modules()<br/>viper/core/plugins.py:53"]
        WALK_PACKAGES["pkgutil.walk_packages()"]
    end
    
    subgraph "Built-in Commands"
        CMD_PATH["viper/core/ui/cmd/"]
        HELP_CMD["help.py<br/>Help Command"]
        UPDATE_CMD["update-modules.py<br/>UpdateModules Command"]
        ABOUT_CMD["about.py<br/>About Command"]
        OTHER_CMDS["open.py, store.py, find.py<br/>Other Built-in Commands"]
    end
    
    subgraph "External Modules"
        MOD_PATH["~/.viper/modules/<br/>cfg.paths.module_path"]
        COMMUNITY_MODS["Community Modules<br/>git clone viper-modules"]
        CUSTOM_MODS["Custom Modules<br/>User-developed"]
    end
    
    subgraph "Abstract Base Classes"
        COMMAND_CLASS["Command<br/>viper/common/abstracts.py:26"]
        MODULE_CLASS["Module<br/>viper/common/abstracts.py:46"]
        ARGPARSE_PARSER["ArgumentParser<br/>viper/common/abstracts.py:11"]
    end
    
    STARTUP --> LOAD_COMMANDS
    STARTUP --> LOAD_MODULES
    LOAD_COMMANDS --> WALK_PACKAGES
    LOAD_MODULES --> WALK_PACKAGES
    
    LOAD_COMMANDS --> CMD_PATH
    CMD_PATH --> HELP_CMD
    CMD_PATH --> UPDATE_CMD
    CMD_PATH --> ABOUT_CMD
    CMD_PATH --> OTHER_CMDS
    
    LOAD_MODULES --> MOD_PATH
    MOD_PATH --> COMMUNITY_MODS
    MOD_PATH --> CUSTOM_MODS
    
    HELP_CMD --> COMMAND_CLASS
    UPDATE_CMD --> COMMAND_CLASS
    ABOUT_CMD --> COMMAND_CLASS
    OTHER_CMDS --> COMMAND_CLASS
    
    COMMUNITY_MODS --> MODULE_CLASS
    CUSTOM_MODS --> MODULE_CLASS
    
    COMMAND_CLASS --> ARGPARSE_PARSER
    MODULE_CLASS --> ARGPARSE_PARSER
```

**Sources:** [viper/core/plugins.py:19-51](), [viper/core/plugins.py:53-87](), [viper/common/abstracts.py:26-44](), [viper/common/abstracts.py:46-78](), [viper/core/ui/cmd/help.py:1-47](), [viper/core/ui/cmd/update-modules.py:1-60]()

### Command vs Module Distinction

| Aspect | Commands | Modules |
|--------|----------|---------|
| **Location** | `viper/core/ui/cmd/` | `~/.viper/modules/` |
| **Base Class** | `Command` | `Module` |
| **Purpose** | System operations, UI functionality | Analysis tools, file processing |
| **Examples** | `help`, `open`, `store`, `find` | `lief`, `office`, `pe`, `yara` |
| **Loading** | `load_commands()` | `load_modules()` |
| **Distribution** | Built into core framework | Community repository or custom |

## Base Class Implementation

Both plugin types inherit from abstract base classes that provide common functionality:

### Command Base Class

The `Command` class provides the foundation for system operations:

```python
# Key attributes from viper/common/abstracts.py:26-44
class Command(object):
    cmd = ""                    # Command name used in CLI
    description = ""            # Help text description  
    command_line = []          # Command line arguments
    args = None                # Parsed arguments
    authors = []               # Author information
    output = []                # Output log entries
    fs_path_completion = False # Enable file path completion
```

### Module Base Class  

The `Module` class is designed for analysis tools:

```python  
# Key attributes from viper/common/abstracts.py:46-78
class Module(object):
    cmd = ''                   # Module name used in CLI
    description = ''           # Help text description
    command_line = []         # Command line arguments  
    args = None               # Parsed arguments
    authors = []              # Author information
    output = []               # Output log entries
    
    def set_commandline(self, command):  # Set command line args
    def usage(self):                     # Print usage information
    def help(self):                      # Print help information  
    def run(self):                       # Main execution method
```

**Sources:** [viper/common/abstracts.py:26-78]()

## Configuration System for Development

The configuration system provides both global settings and module-specific overrides:

```mermaid
graph LR
    subgraph "Configuration Discovery"
        CONFIG_PATHS["Config Path Priority<br/>1. ./viper.conf<br/>2. ~/.viper/viper.conf<br/>3. /etc/viper/viper.conf"]
        CONFIG_CLASS["Config Class<br/>viper/core/config.py:16"]
        SAMPLE_CONFIG["viper/data/viper.conf.sample<br/>Default Template"]
    end
    
    subgraph "Development Settings"
        MODULE_PATH["paths.module_path<br/>~/.viper/ (default)"]
        HTTP_CLIENT["http_client<br/>Proxy & TLS Settings"]
        LOGGER_CONFIG["Logging Configuration"]
    end
    
    subgraph "Runtime Configuration"
        GLOBAL_CONFIG["__config__<br/>Global Instance"]
        PARSE_HTTP["parse_http_client()<br/>Module-specific Overrides"]
        CONFIG_GET["get(section)<br/>Section Access"]
    end
    
    CONFIG_PATHS --> CONFIG_CLASS
    CONFIG_CLASS --> SAMPLE_CONFIG
    CONFIG_CLASS --> MODULE_PATH
    CONFIG_CLASS --> HTTP_CLIENT
    CONFIG_CLASS --> LOGGER_CONFIG
    
    CONFIG_CLASS --> GLOBAL_CONFIG
    GLOBAL_CONFIG --> PARSE_HTTP
    GLOBAL_CONFIG --> CONFIG_GET
```

**Sources:** [viper/core/config.py:16-189]()

## Testing Infrastructure

Viper uses a comprehensive testing setup with multiple Python versions and code quality checks:

### Tox Configuration

The testing environment supports multiple Python versions and includes style checking:

| Environment | Purpose | Python Versions |
|-------------|---------|-----------------|
| **py34-py37** | Unit tests | 3.4, 3.5, 3.6, 3.7 |
| **pep8** | Code style | All |
| **pytest** | Test runner | All |
| **flake8** | Linting | All |

### CI/CD Pipeline

```mermaid
graph TD
    subgraph "GitHub Integration"
        GITHUB_PUSH["GitHub Push/PR"]
        TRAVIS_TRIGGER["Travis CI Trigger<br/>.travis.yml"]
    end
    
    subgraph "Environment Setup"
        INSTALL_DEPS["System Dependencies<br/>gcc, libssl, ssdeep, etc."]
        INSTALL_PYTHON["Python Dependencies<br/>tox-travis, pip install -e ."]
        UPDATE_MODULES["Update Modules<br/>echo 'update-modules' | viper"]
    end
    
    subgraph "Test Execution"
        RUN_TESTS["tox<br/>Multi-Python Testing"]
        RUN_PEP8["tox -e pep8<br/>Style Checking"]
        TEST_VIPER["echo 'exit' | viper<br/>Basic Functionality"]
    end
    
    GITHUB_PUSH --> TRAVIS_TRIGGER
    TRAVIS_TRIGGER --> INSTALL_DEPS
    INSTALL_DEPS --> INSTALL_PYTHON
    INSTALL_PYTHON --> UPDATE_MODULES
    UPDATE_MODULES --> RUN_TESTS
    RUN_TESTS --> RUN_PEP8
    RUN_PEP8 --> TEST_VIPER
```

**Sources:** [.travis.yml:1-37](), [tox.ini:1-68]()

## Development Workflow

### Setting Up Development Environment

1. **Clone Repository**: `git clone https://github.com/viper-framework/viper.git`
2. **Install in Development Mode**: `pip install -e .`
3. **Update Community Modules**: `echo "update-modules" | viper`
4. **Install Testing Dependencies**: `pip install tox pytest`

### Creating Commands

Built-in commands are created in `viper/core/ui/cmd/` and must inherit from the `Command` class:

```python
# Example structure based on viper/core/ui/cmd/help.py:9-47
from viper.common.abstracts import Command

class MyCommand(Command):
    cmd = "mycmd"
    description = "Description of my command"
    
    def run(self, *args):
        # Command implementation
        self.log("info", "Command executed")
```

### Creating Modules

Analysis modules are placed in `~/.viper/modules/` and inherit from the `Module` class:

```python  
# Example structure based on viper/common/abstracts.py:46-78
from viper.common.abstracts import Module

class MyModule(Module):
    cmd = 'mymodule'
    description = 'Description of my analysis module'
    
    def __init__(self):
        super(MyModule, self).__init__()
        # Add argument parser configuration
        
    def run(self):
        super(MyModule, self).run()
        # Module analysis implementation
```

### Version Management

Version information is centralized in a single location to avoid import dependencies:

- **Version File**: [viper/common/version.py:10-11]()
- **Format**: `__version_info__ = ('2', '0-rc11')`
- **Usage**: Imported by `setup.py` and other components

**Sources:** [viper/common/version.py:1-12](), [setup.py:9](), [viper/core/ui/cmd/help.py:9-47](), [viper/core/ui/cmd/update-modules.py:15-60]()

## Package Distribution

The framework uses `setuptools` for packaging with automatic package discovery:

### Key Distribution Components

| Component | Purpose | Location |
|-----------|---------|----------|
| **Entry Points** | CLI script generation | [setup.py:49-52]() |
| **Package Discovery** | Automatic package inclusion | [setup.py:14-21]() |
| **Dependencies** | Required packages | [setup.py:57-67]() |
| **Package Data** | Non-Python files | [setup.py:23-37]() |

### Dependencies

Core dependencies include:
- `python-magic==0.4.18` - File type detection
- `requests[socks]==2.24.0` - HTTP client with SOCKS support  
- `sqlalchemy==1.3.13` - Database ORM
- `terminaltables==3.1.0` - CLI table formatting
- `pydeep==0.4` - ssdeep fuzzy hashing

**Sources:** [setup.py:40-86]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.travis.yml](.travis.yml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [setup.py](setup.py)
- [tox.ini](tox.ini)
- [viper/common/autorun.py](viper/common/autorun.py)
- [viper/core/storage.py](viper/core/storage.py)

</details>



## Purpose and Scope

This page covers setting up a development environment for contributing to the Viper framework, including dependency management, testing infrastructure, and the CI/CD pipeline. It focuses on the technical setup required to develop, test, and build Viper components.

For information about creating custom analysis modules, see [Creating Modules](#6.2). For testing best practices and framework details, see [Testing](#6.3). For build and distribution processes, see [Build and Distribution](#6.4).

## Development Environment Prerequisites

### System Dependencies

Viper requires several system-level dependencies that must be installed before setting up the development environment:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Build Tools | `gcc`, `swig` | Compiling native extensions |
| Security Libraries | `libssl-dev`, `libfuzzy-dev` | Cryptographic and fuzzy hashing support |
| Archive Tools | `p7zip-full`, `unrar` | Archive extraction capabilities |
| Analysis Tools | `ssdeep`, `clamav-daemon` | File analysis and malware scanning |
| Network Tools | `tor`, `python-socks` | Network proxy support |

### Python Version Support

Viper supports multiple Python versions as defined in the CI configuration:

- Python 3.6 (stable and development versions)
- Python 3.7 (stable and development versions) 
- Python 3.8 (stable and development versions)

Sources: [.travis.yml:10-16](), [setup.py:77-82]()

## Development Environment Setup

### Repository Structure and Submodules

The development setup includes test files managed as Git submodules:

```mermaid
graph TB
    REPO["viper repository"]
    SUBMODULE["tests/viper-test-files"]
    BRANCH["master branch"]
    
    REPO --> SUBMODULE
    SUBMODULE --> BRANCH
    
    REPO -.-> TOX_INIT["tox initialization"]
    TOX_INIT --> GIT_SYNC["git submodule sync -q"]
    GIT_SYNC --> GIT_UPDATE["git submodule update --init"]
```

**Development Environment Initialization Workflow**

Sources: [.gitmodules:1-4](), [tox.ini:30-31]()

### Installation Process

The development installation follows this sequence:

1. **Clone Repository**: Get the source code from GitHub
2. **Install Development Dependencies**: Use pip to install the package in development mode
3. **Initialize Submodules**: Pull test files and fixtures
4. **Update Modules**: Initialize Viper's module system
5. **Verify Installation**: Run basic functionality tests

```mermaid
graph LR
    CLONE["git clone"] --> INSTALL["pip install -e ."]
    INSTALL --> SUBMODULES["git submodule update --init"]
    SUBMODULES --> VIPER_UPDATE["echo 'update-modules' | viper"]
    VIPER_UPDATE --> VERIFY["echo 'exit' | viper"]
```

**Development Installation Pipeline**

Sources: [.travis.yml:25-34](), [tox.ini:30-34]()

## Testing Infrastructure

### Tox Configuration System

The testing infrastructure uses `tox` for environment management and test execution:

```mermaid
graph TB
    subgraph "Test Environments"
        PEP8["pep8<br/>Code Style"]
        PY34["py34<br/>Python 3.4"]
        PY35["py35<br/>Python 3.5"] 
        PY36["py36<br/>Python 3.6"]
        PY37["py37<br/>Python 3.7"]
    end
    
    subgraph "Test Dependencies"
        TOX["tox"]
        PYTEST["pytest"]
        PYTEST_COV["pytest-cov"]
        COVERAGE["coverage"]
        MOCK["mock"]
    end
    
    subgraph "Test Commands"
        GIT_SYNC["git submodule sync -q"]
        GIT_UPDATE["git submodule update --init"]
        VIPER_CLEAN["rm -rf {toxworkdir}/.viper"]
        VIPER_UPDATE["bash -c 'echo update-modules | viper'"]
        PYTEST_RUN["pytest {posargs}"]
    end
    
    PEP8 --> FLAKE8["flake8 . viper"]
    PY34 --> GIT_SYNC
    PY35 --> GIT_SYNC
    PY36 --> GIT_SYNC
    PY37 --> GIT_SYNC
    
    GIT_SYNC --> GIT_UPDATE
    GIT_UPDATE --> VIPER_CLEAN
    VIPER_CLEAN --> VIPER_UPDATE
    VIPER_UPDATE --> PYTEST_RUN
```

**Tox Testing Environment Architecture**

### Test Execution Workflow

The test workflow includes environment preparation and cleanup:

| Phase | Action | Purpose |
|-------|--------|---------|
| Preparation | `git submodule sync -q` | Synchronize test file submodules |
| Setup | `git submodule update --init` | Initialize test fixtures |
| Clean | `rm -rf {toxworkdir}/.viper` | Remove previous test state |
| Initialize | `echo "update-modules" \| viper` | Update Viper module registry |
| Verify | `echo "exit" \| viper` | Test basic Viper functionality |
| Test | `pytest {posargs}` | Execute test suite |

Sources: [tox.ini:29-37](), [tox.ini:10-21]()

## CI/CD Pipeline

### Travis CI Configuration

The continuous integration pipeline uses Travis CI with Ubuntu Bionic distribution:

```mermaid
graph TD
    subgraph "CI Environment"
        BIONIC["Ubuntu Bionic"]
        CACHE["pip: true"]
        MATRIX["Python 3.6, 3.7, 3.8<br/>(stable + dev)"]
    end
    
    subgraph "Setup Phase"
        APT_UPDATE["sudo apt-get update -qq"]
        INSTALL_DEPS["Install system dependencies"]
        CLAMAV_SETUP["ClamAV service configuration"]
    end
    
    subgraph "Installation Phase"
        PIP_TOX["pip install -U tox-travis"]
        PIP_INSTALL["pip install -e ."]
        VIPER_MODULES["echo 'update-modules' | viper"]
        SERVICE_RESTART["sudo service clamav-daemon restart"]
    end
    
    subgraph "Test Phase"
        VIPER_TEST["echo 'exit' | viper"]
        TOX_RUN["tox"]
        PEP8_CHECK["tox -e pep8"]
    end
    
    BIONIC --> APT_UPDATE
    APT_UPDATE --> INSTALL_DEPS
    INSTALL_DEPS --> CLAMAV_SETUP
    CLAMAV_SETUP --> PIP_TOX
    PIP_TOX --> PIP_INSTALL
    PIP_INSTALL --> VIPER_MODULES
    VIPER_MODULES --> SERVICE_RESTART
    SERVICE_RESTART --> VIPER_TEST
    VIPER_TEST --> TOX_RUN
    TOX_RUN --> PEP8_CHECK
```

**Travis CI Pipeline Architecture**

Sources: [.travis.yml:1-37]()

### Code Quality Enforcement

The CI pipeline enforces code quality through `flake8` configuration:

- **Maximum Line Length**: 400 characters
- **Excluded Paths**: `.tox`, `.git`, `build`, `dist`, `tests`, `*.pyc`, `*.egg-info`
- **Special Exclusions**: `viper/modules/pymacho_helper`, `viper/modules/pdftools`

Sources: [tox.ini:41-67]()

## Build and Distribution System

### Build Targets

The build system provides several targets through the Makefile:

```mermaid
graph LR
    subgraph "Build Commands"
        CLEAN["make clean<br/>Remove build artifacts"]
        DIST["make dist<br/>python3 setup.py sdist bdist_wheel"]
        UPLOAD["make upload<br/>twine upload dist/*"]
        TEST_UPLOAD["make test-upload<br/>twine upload to test.pypi.org"]
    end
    
    subgraph "Artifacts"
        BUILD_DIR["build/"]
        DIST_DIR["dist/"]
        EGG_INFO["*.egg-info/"]
        SDIST["source distribution"]
        WHEEL["wheel distribution"]
    end
    
    CLEAN --> BUILD_DIR
    CLEAN --> DIST_DIR  
    CLEAN --> EGG_INFO
    DIST --> SDIST
    DIST --> WHEEL
    UPLOAD --> SDIST
    UPLOAD --> WHEEL
    TEST_UPLOAD --> SDIST
    TEST_UPLOAD --> WHEEL
```

**Build System Architecture**

### Package Configuration

The `setup.py` configuration defines the package structure:

- **Entry Point**: `viper = viper.core.ui.main:main`
- **Package Discovery**: Automatic discovery using `get_packages("viper")`
- **Package Data**: Automatic inclusion using `get_package_data("viper")`
- **Dependencies**: Core requirements for framework operation

Sources: [Makefile:1-14](), [setup.py:40-86]()

## Development Workflow

### Local Development Process

1. **Environment Setup**: Install dependencies and initialize submodules
2. **Code Changes**: Implement features or fixes
3. **Local Testing**: Run `tox` to test across Python versions
4. **Style Checking**: Run `tox -e pep8` for code quality validation
5. **Manual Testing**: Use `viper` command to test functionality
6. **CI Validation**: Push changes to trigger Travis CI pipeline

### Package Distribution Files

The distribution includes specific files managed by `MANIFEST.in`:

| File Type | Pattern | Purpose |
|-----------|---------|---------|
| Documentation | `LICENSE`, `README.*`, `CHANGELOG` | Project information |
| Configuration | `viper/data/viper.conf.sample` | Default configuration template |
| Web Settings | `settings_local.py.sample` | Django configuration template |
| Analysis Data | `data/peid/*`, `data/yara/*` | Signature and rule files |

Sources: [MANIFEST.in:1-12]()

---

# Page: Creating Modules

# Creating Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
- [viper/common/abstracts.py](viper/common/abstracts.py)
- [viper/common/colors.py](viper/common/colors.py)
- [viper/core/ui/cmd/analysis.py](viper/core/ui/cmd/analysis.py)
- [viper/core/ui/cmd/notes.py](viper/core/ui/cmd/notes.py)
- [viper/data/viper.conf.sample](viper/data/viper.conf.sample)
- [viper/data/yara/rats.yara](viper/data/yara/rats.yara)

</details>



This document provides a comprehensive guide for developing custom analysis modules for the Viper framework. It covers the module architecture, required interfaces, and best practices for extending Viper's analytical capabilities.

For information about using existing modules, see [Analysis Modules](#5). For details about the overall plugin architecture, see [Plugin Architecture](#3.5).

## Module Architecture Overview

Viper's module system provides a standardized interface for extending the framework's analytical capabilities. All modules inherit from a common base class and follow consistent patterns for argument parsing, session access, and output generation.

**Module Architecture**
```mermaid
graph TB
    ModuleBase["Module (abstracts.py)"]
    ModuleLoader["Plugin Loader"]
    CustomModule["Custom Module"]
    
    ModuleBase --> CustomModule
    ModuleLoader --> ModuleBase
    
    CustomModule --> SessionManager["__sessions__"]
    CustomModule --> Database["Database()"]
    CustomModule --> Config["__config__"]
    CustomModule --> ArgumentParser["ArgumentParser"]
    
    SessionManager --> FileObject["File Object"]
    Database --> SQLiteDB["viper.db"]
    Config --> ViperConf["viper.conf"]
    
    CustomModule --> OutputLog["self.log()"]
    OutputLog --> ConsoleOutput["Console Output"]
    OutputLog --> WebOutput["Web Interface"]
```

Sources: [viper/common/abstracts.py:46-79](), [docs/source/customize/index.rst:1-262]()

## Module Base Class Interface

All Viper modules must inherit from the `Module` class defined in `viper.common.abstracts`. This base class provides the essential interface and functionality that modules need to integrate with the framework.

**Core Module Interface**
```mermaid
graph LR
    Module["Module Class"] --> RequiredAttrs["Required Attributes"]
    Module --> RequiredMethods["Required Methods"]
    Module --> InheritedMethods["Inherited Methods"]
    
    RequiredAttrs --> cmd["cmd: str"]
    RequiredAttrs --> description["description: str"]
    RequiredAttrs --> runMethod["run(): method"]
    
    RequiredMethods --> initMethod["__init__()"]
    RequiredMethods --> runMethod
    
    InheritedMethods --> logMethod["log(type, data)"]
    InheritedMethods --> setCommandline["set_commandline()"]
    InheritedMethods --> usageMethod["usage()"]
    InheritedMethods --> helpMethod["help()"]
```

### Required Attributes

Every module must define these class attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `cmd` | `str` | Command name used to invoke the module |
| `description` | `str` | Brief description shown in help text |
| `authors` | `list` | Optional list of module authors |

### Essential Methods

The `run()` method is the main entry point that must be implemented by every module. The `__init__()` method should call the parent constructor and set up argument parsing.

Sources: [viper/common/abstracts.py:46-79](), [docs/source/customize/index.rst:14-27]()

## Creating a Basic Module

Here's the minimal structure for a Viper module:

**Basic Module Structure**
```mermaid
graph TD
    ModuleFile["my_module.py"] --> ImportModule["from viper.common.abstracts import Module"]
    ModuleFile --> ClassDef["class MyModule(Module)"]
    
    ClassDef --> Attributes["Class Attributes"]
    ClassDef --> InitMethod["__init__() method"]
    ClassDef --> RunMethod["run() method"]
    
    Attributes --> cmd["cmd = 'mycommand'"]
    Attributes --> description["description = 'Module description'"]
    Attributes --> authors["authors = ['Your Name']"]
    
    InitMethod --> SuperInit["super().__init__()"]
    InitMethod --> ParserSetup["Setup ArgumentParser"]
    
    RunMethod --> SuperRun["super().run()"]
    RunMethod --> Logic["Module Logic"]
```

The module file should be placed in the `modules/` directory where Viper will automatically discover and load it. Modules can be organized in subdirectories within the `modules/` folder.

Sources: [docs/source/customize/index.rst:9-27](), [viper/common/abstracts.py:46-79]()

## Argument Parsing

Modules use Python's `argparse` library through a custom `ArgumentParser` class that integrates with Viper's error handling system. Arguments are configured in the `__init__` method and parsed in the `run` method.

**Argument Processing Flow**
```mermaid
graph TD
    InitPhase["Module.__init__()"] --> CreateParser["self.parser = ArgumentParser()"]
    CreateParser --> AddArgs["self.parser.add_argument()"]
    
    RunPhase["Module.run()"] --> SuperRun["super().run()"]
    SuperRun --> ParseArgs["self.parser.parse_args()"]
    ParseArgs --> ArgsAvailable["self.args available"]
    
    ParseArgs --> ErrorHandling["ArgumentErrorCallback"]
    ErrorHandling --> LogError["self.log() error"]
    
    ArgsAvailable --> ProcessArgs["Process self.args.argument"]
    ProcessArgs --> ModuleLogic["Execute module logic"]
```

The `ArgumentParser` class in `viper.common.abstracts` extends the standard `argparse.ArgumentParser` to raise `ArgumentErrorCallback` exceptions instead of calling `sys.exit()`, allowing proper error handling within the Viper environment.

Sources: [viper/common/abstracts.py:11-24](), [docs/source/customize/index.rst:29-56]()

## Accessing Session Data

Modules access the currently opened file and session information through the `__sessions__` global object. This provides access to file metadata, path information, and session management.

**Session Access Pattern**
```mermaid
graph TD
    Module["Module.run()"] --> CheckSession["__sessions__.is_set()"]
    CheckSession -->|No| NoSession["Log error and return"]
    CheckSession -->|Yes| AccessFile["__sessions__.current.file"]
    
    AccessFile --> FileAttrs["File Attributes"]
    FileAttrs --> path["file.path"]
    FileAttrs --> name["file.name"]
    FileAttrs --> hashes["file.md5, sha256, etc."]
    FileAttrs --> metadata["file.size, type, mime"]
    FileAttrs --> tags["file.tags"]
    
    AccessFile --> SessionAttrs["Session Attributes"]
    SessionAttrs --> sessionId["session.id"]
    SessionAttrs --> createdAt["session.created_at"]
```

Common session access patterns include checking if a session is active, accessing file attributes for analysis, and using the file path to read file contents.

Sources: [docs/source/customize/index.rst:137-190](), [viper/core/ui/cmd/analysis.py:36-46]()

## Database Integration

Modules can interact with Viper's database to store analysis results, search for files, and manage metadata. The `Database` class provides methods for finding files, adding notes, and storing analysis data.

**Database Operations**
```mermaid
graph TD
    Module["Module"] --> ImportDB["from viper.core.database import Database"]
    ImportDB --> CreateDB["db = Database()"]
    
    CreateDB --> FindOps["Find Operations"]
    CreateDB --> StoreOps["Store Operations"]
    CreateDB --> ManageOps["Management Operations"]
    
    FindOps --> findAll["db.find(key='all')"]
    FindOps --> findTag["db.find(key='tag', value='malware')"]
    FindOps --> findHash["db.find(key='sha256', value=hash)"]
    
    StoreOps --> addNote["db.add_note()"]
    StoreOps --> addAnalysis["Store analysis results"]
    
    ManageOps --> deleteNote["db.delete_note()"]
    ManageOps --> editNote["db.edit_note()"]
```

The database interface allows modules to verify that files are stored in the repository before performing analysis and to save analysis results for later retrieval.

Sources: [docs/source/customize/index.rst:192-223](), [viper/core/ui/cmd/analysis.py:40-46](), [viper/core/ui/cmd/notes.py:38-44]()

## Configuration Management

Modules can access configuration values from `viper.conf` using the `__config__` object. This allows modules to store user-configurable settings outside of the module code.

**Configuration Access**
```mermaid
graph TD
    ConfigFile["viper.conf"] --> Sections["Configuration Sections"]
    Sections --> HttpClient["[http_client]"]
    Sections --> ModuleSection["[module_name]"]
    Sections --> GlobalSection["[other_sections]"]
    
    Module["Module"] --> ImportConfig["from viper.core.config import __config__"]
    ImportConfig --> AccessConfig["cfg = __config__"]
    AccessConfig --> ReadValues["cfg.section.option"]
    
    HttpClient --> HttpSettings["Proxy, TLS settings"]
    HttpSettings --> ParseHttp["cfg.parse_http_client()"]
    ParseHttp --> RequestsConfig["Ready for requests library"]
```

The configuration system supports HTTP client settings that can be used across modules, as well as module-specific configuration sections for custom settings.

Sources: [docs/source/customize/index.rst:57-135](), [viper/data/viper.conf.sample:52-74]()

## Output and Logging

Viper provides a structured logging system through the `self.log()` method that supports different output types and integrates with both the console and web interfaces.

### Output Types

| Type | Purpose | Display |
|------|---------|---------|
| `info` | General information | `[*] message` |
| `warning` | Warning messages | `[!] message` (yellow) |
| `error` | Error messages | `[!] message` (red) |
| `success` | Success messages | `[+] message` (green) |
| `item` | List items | `- message` |
| `table` | Tabular data | Formatted table |

### Table Output

For structured data, use the `table` output type with a dictionary containing `header` and `rows` keys:

```python
self.log('table', dict(
    header=['Column 1', 'Column 2'],
    rows=[
        ['Row 1 Data', 'Row 1 Data'],
        ['Row 2 Data', 'Row 2 Data']
    ]
))
```

Sources: [docs/source/customize/index.rst:225-262](), [viper/common/abstracts.py:60-65]()

## Module Development Lifecycle

Understanding how modules are loaded and executed helps in developing robust modules that integrate properly with the Viper framework.

**Module Lifecycle**
```mermaid
graph TD
    Startup["Viper Startup"] --> Discovery["Module Discovery"]
    Discovery --> ScanDirs["Scan modules/ directory"]
    ScanDirs --> LoadModules["Load .py files"]
    LoadModules --> ValidateModule["Validate Module class"]
    
    ValidateModule --> RegisterModule["Register module"]
    RegisterModule --> Available["Module available in console"]
    
    UserInput["User runs module"] --> CreateInstance["Instantiate module class"]
    CreateInstance --> SetCommandline["set_commandline(args)"]
    SetCommandline --> RunModule["module.run()"]
    
    RunModule --> ParseArgs["Parse arguments"]
    ParseArgs --> ExecuteLogic["Execute module logic"]
    ExecuteLogic --> GenerateOutput["Generate output via log()"]
    GenerateOutput --> StoreResults["Store in module.output"]
```

Modules are loaded dynamically at startup, instantiated fresh for each execution, and their output is captured for potential storage in the database.

Sources: [viper/common/abstracts.py:57-78](), [docs/source/customize/index.rst:9-13]()

## Best Practices

### Module Structure
- Place modules in appropriate subdirectories within `modules/`
- Use descriptive command names that don't conflict with existing modules
- Include comprehensive help text and argument descriptions
- Always include author information in the `authors` attribute

### Error Handling
- Always check if a session is active before accessing file data
- Verify that files exist in the database before performing analysis
- Use try-catch blocks around external library calls
- Provide meaningful error messages through `self.log('error', message)`

### Performance Considerations
- Cache expensive computations when possible
- Use appropriate data structures for large datasets
- Consider memory usage when processing large files
- Provide progress indicators for long-running operations

### Integration Guidelines
- Use the provided configuration system for user settings
- Leverage the database interface for storing persistent data
- Follow the established output patterns for consistency
- Test modules with various file types and edge cases

Sources: [docs/source/customize/index.rst](), [viper/common/abstracts.py](), [viper/core/ui/cmd/analysis.py]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/common/test_objects.py](tests/common/test_objects.py)
- [tests/core/test_database.py](tests/core/test_database.py)
- [tests/core/ui/__init__.py](tests/core/ui/__init__.py)
- [tests/core/ui/test_commands.py](tests/core/ui/test_commands.py)
- [tests/core/ui/test_console.py](tests/core/ui/test_console.py)
- [tests/modules/test_apk.py](tests/modules/test_apk.py)
- [tests/modules/test_clamav.py](tests/modules/test_clamav.py)
- [tests/modules/test_email.py](tests/modules/test_email.py)
- [tests/modules/test_fuzzy.py](tests/modules/test_fuzzy.py)
- [tests/modules/test_office.py](tests/modules/test_office.py)
- [tests/modules/test_pe.py](tests/modules/test_pe.py)
- [tests/test_usecases.py](tests/test_usecases.py)
- [viper/common/exceptions.py](viper/common/exceptions.py)

</details>



This document covers the testing framework and practices used in the Viper malware analysis framework. It explains how tests are organized, how to write new tests, and the testing infrastructure that ensures code quality and reliability across all components.

For information about setting up a development environment, see [Development Setup](#6.1). For guidance on creating modules that need testing, see [Creating Modules](#6.2).

## Testing Framework Overview

Viper uses **pytest** as its primary testing framework, providing comprehensive test coverage across all system components. The testing approach emphasizes functional testing of user-facing features, module behavior validation, and cross-platform compatibility verification.

The test suite is designed to validate:
- Command-line interface functionality
- Analysis module behavior  
- Database operations and ORM models
- Session management and project isolation
- File handling and storage operations
- External service integrations
- Python 2/3 compatibility (where applicable)
- Unicode and encoding edge cases

Sources: [tests/core/ui/test_commands.py:1-237](), [tests/modules/test_apk.py:1-140](), [tests/test_usecases.py:1-173]()

## Test Organization and Structure

### Directory Structure

Tests are organized hierarchically to mirror the main codebase structure:

```
tests/
├── core/                    # Core framework tests
│   ├── ui/                  # User interface tests
│   │   ├── test_commands.py # Built-in command tests
│   │   └── test_console.py  # Console interface tests
│   └── test_database.py     # Database and ORM tests
├── modules/                 # Analysis module tests
│   ├── test_apk.py         # Android APK analysis
│   ├── test_pe.py          # PE file analysis
│   ├── test_office.py      # Office document analysis
│   ├── test_email.py       # Email parsing
│   ├── test_fuzzy.py       # Fuzzy hashing
│   └── test_clamav.py      # ClamAV integration
├── common/                  # Common component tests
│   └── test_objects.py     # Core object tests
├── test_usecases.py        # End-to-end use case tests
└── conftest.py             # Pytest configuration and fixtures
```

**Test Organization Diagram**

```mermaid
graph TB
    subgraph "Test Categories"
        UNIT[Unit Tests<br/>Individual Functions]
        INTEGRATION[Integration Tests<br/>Component Interaction]
        FUNCTIONAL[Functional Tests<br/>User Workflows]
        COMPATIBILITY[Compatibility Tests<br/>Python 2/3, Unicode]
    end
    
    subgraph "Test Structure"
        COMMANDS["TestCommands<br/>test_commands.py"]  
        MODULES["TestAPK, TestPE, TestOffice<br/>test_*.py"]
        DATABASE["TestMalware, TestDatabase<br/>test_database.py"]
        OBJECTS["TestFile, TestMispEvent<br/>test_objects.py"]
        CONSOLE["TestConsole<br/>test_console.py"]
        USECASES["TestUseCases<br/>test_usecases.py"]
    end
    
    subgraph "Core Systems Tested"
        CMD_SYS[load_commands]
        SESSION_SYS[__sessions__]
        DB_SYS[Database]
        PROJECT_SYS[Project]
        MODULE_SYS[__modules__]
    end
    
    UNIT --> MODULES
    INTEGRATION --> COMMANDS
    FUNCTIONAL --> USECASES
    COMPATIBILITY --> USECASES
    
    COMMANDS --> CMD_SYS
    COMMANDS --> SESSION_SYS
    DATABASE --> DB_SYS
    USECASES --> PROJECT_SYS
    MODULES --> MODULE_SYS
```

Sources: [tests/core/ui/test_commands.py:22-237](), [tests/modules/test_apk.py:19-140](), [tests/core/test_database.py:88-127]()

### Test Class Structure

Each test file follows a consistent class-based organization pattern:

| Test Class Pattern | Purpose | Example |
|-------------------|---------|---------|
| `TestCommands` | Built-in command functionality | [tests/core/ui/test_commands.py:22]() |
| `TestAPK`, `TestPE`, etc. | Analysis module behavior | [tests/modules/test_apk.py:22]() |
| `TestDatabase` | Database operations | [tests/core/test_database.py:88]() |
| `TestUseCases` | End-to-end workflows | [tests/test_usecases.py:27]() |

Sources: [tests/core/ui/test_commands.py:22](), [tests/modules/test_apk.py:22](), [tests/core/test_database.py:88]()

## Test Infrastructure and Tools

### Core Testing Components

**Testing Infrastructure Flow**

```mermaid
graph LR
    subgraph "Test Execution"
        PYTEST["pytest"]
        CAPSYS["capsys fixture<br/>output capture"]
        MOCK["unittest.mock<br/>mocking"]
        FIXTURES["conftest.py<br/>shared fixtures"]
    end
    
    subgraph "Test Data"
        FIXTURE_DIR["FIXTURE_DIR<br/>test files"]
        CLEANDIR["cleandir fixture<br/>temporary directories"]  
        SAMPLE_FILES["chromeinstall-8u31.exe<br/>hello-world.apk<br/>Douglas-Resume.doc"]
    end
    
    subgraph "Test Utilities"
        LOAD_COMMANDS["load_commands()<br/>command loading"]
        LOAD_MODULES["__modules__<br/>module loading"]
        SESSIONS["__sessions__<br/>session management"]
    end
    
    PYTEST --> CAPSYS
    PYTEST --> MOCK
    PYTEST --> FIXTURES
    
    FIXTURES --> FIXTURE_DIR
    FIXTURES --> CLEANDIR
    FIXTURES --> SAMPLE_FILES
    
    LOAD_COMMANDS --> SESSIONS
    LOAD_MODULES --> SESSIONS
```

Sources: [tests/conftest.py](), [tests/core/ui/test_commands.py:15-23](), [tests/modules/test_apk.py:9-19]()

### Key Testing Tools

**pytest Framework**: Primary test runner with parametrized testing support
- [tests/modules/test_apk.py:47]() - `@pytest.mark.parametrize` for multiple test inputs
- [tests/test_usecases.py:34]() - `@pytest.mark.usefixtures` for fixture usage

**Output Capture**: `capsys` fixture captures stdout/stderr for validation
- [tests/core/ui/test_commands.py:33-38]() - Help command output verification
- [tests/modules/test_pe.py:62-73]() - PE analysis result capture

**Mocking**: `unittest.mock` for external dependencies and user input
- [tests/test_usecases.py:21-24]() - Mock import handling for Python 2/3
- [tests/core/ui/test_commands.py:176-177]() - User input simulation

**Test Fixtures**: Shared test resources and cleanup
- [tests/conftest.py]() - `FIXTURE_DIR` constant for test data location
- [tests/modules/test_office.py:105]() - `@pytest.mark.usefixtures("cleandir")` for temporary directories

Sources: [tests/core/ui/test_commands.py:9-19](), [tests/test_usecases.py:20-25](), [tests/modules/test_apk.py:9-16]()

## Writing Tests

### Test Method Patterns  

**Basic Test Structure**:
```python
def test_function_name(self, capsys):
    # Setup
    instance = target_class()
    instance.command_line = ["-option", "value"]
    
    # Execute  
    instance.run()
    
    # Verify
    out, err = capsys.readouterr()
    assert re.search(r"expected_pattern", out)
```

**Session-based Testing**:
```python
def test_with_session(self, capsys):
    __sessions__.new(os.path.join(FIXTURE_DIR, "test_file"))
    instance = module_class()
    instance.command_line = ["-flag"]
    instance.run()
    out, err = capsys.readouterr()
    assert "expected_result" in out
```

Sources: [tests/modules/test_apk.py:47-56](), [tests/core/ui/test_commands.py:40-47]()

### Common Test Patterns

| Pattern | Usage | Example |
|---------|-------|---------|
| Help Testing | Validate command help output | [tests/core/ui/test_commands.py:33-38]() |
| Session Management | Test file/event operations | [tests/modules/test_apk.py:48-56]() |
| Output Validation | Verify command results | [tests/modules/test_pe.py:78-89]() |
| Error Handling | Test invalid inputs | [tests/modules/test_apk.py:31-35]() |
| Mocked Input | Simulate user interaction | [tests/test_usecases.py:46-49]() |

### Parametrized Testing

Tests often use parametrization to test multiple scenarios:

```python
@pytest.mark.parametrize("filename, expected", [
    ("chromeinstall-8u31.exe", "expected_hash"),
    ("hello-world.apk", "expected_package"),
])
def test_analysis(self, capsys, filename, expected):
    __sessions__.new(os.path.join(FIXTURE_DIR, filename))
    # Test implementation
```

Sources: [tests/modules/test_apk.py:47](), [tests/modules/test_pe.py:59-73](), [tests/test_usecases.py:35-38]()

## Test Categories and Coverage

### Core Framework Tests

**Command System Testing** - [tests/core/ui/test_commands.py]()
- Built-in command functionality (`help`, `open`, `store`, `find`, `tags`, `notes`)
- Session management operations (`sessions`, `projects`)  
- File operations (`copy`, `delete`, `export`, `rename`)
- Database interactions and project switching

**Console Interface Testing** - [tests/core/ui/test_console.py]()
- Interactive console startup and command processing
- Output redirection functionality
- Session context switching between files and MISP events

**Database Testing** - [tests/core/test_database.py]()
- ORM model validation (`Malware`, `Tag`, `Note`, `Analysis`)
- Database operations and data persistence
- Unicode handling in database storage

Sources: [tests/core/ui/test_commands.py:22-237](), [tests/core/ui/test_console.py:20-72](), [tests/core/test_database.py:15-127]()

### Analysis Module Tests

**Binary Analysis Testing**:
- **PE Module** - [tests/modules/test_pe.py]() - PE header parsing, section analysis, security features
- **APK Module** - [tests/modules/test_apk.py]() - Android package analysis, permissions, certificates

**Document Analysis Testing**:
- **Office Module** - [tests/modules/test_office.py]() - Metadata extraction, VBA analysis, stream parsing
- **Email Module** - [tests/modules/test_email.py]() - Email parsing, attachment extraction

**Security Tool Integration**:
- **ClamAV Module** - [tests/modules/test_clamav.py]() - Antivirus scanning integration
- **Fuzzy Module** - [tests/modules/test_fuzzy.py]() - Similarity analysis and clustering

Sources: [tests/modules/test_pe.py:22-140](), [tests/modules/test_apk.py:22-140](), [tests/modules/test_office.py:20-128]()

### Use Case and Integration Tests

**End-to-End Workflows** - [tests/test_usecases.py]()
- File storage with various encodings and filenames
- Unicode handling across Python 2/3 versions
- Project operations and file management workflows
- Cross-platform compatibility validation

**Core Object Testing** - [tests/common/test_objects.py]()
- `File` object initialization and property access
- `MispEvent` object parsing and data extraction
- Unicode filename handling

Sources: [tests/test_usecases.py:27-173](), [tests/common/test_objects.py:13-59]()

## Test Data and Fixtures

### Test File Organization

The test suite uses a `FIXTURE_DIR` containing various sample files for analysis:

| File Type | Examples | Purpose |
|-----------|----------|---------|
| PE Executables | `chromeinstall-8u31.exe`, `cmd.exe` | Binary analysis testing |
| APK Files | `hello-world.apk` | Android package analysis |  
| Office Documents | `Douglas-Resume.doc` | Document parsing and VBA analysis |
| Email Files | `junk.eml`, `unicode.msg` | Email parsing validation |
| Text Files | `ascii.txt`, `with blank.txt`, `dümmy.txt` | Unicode and encoding tests |
| MISP Events | `58e902cd-dae8-49b9-882b-186c02de0b81.json` | Threat intelligence testing |

Sources: [tests/conftest.py:19](), [tests/modules/test_apk.py:47](), [tests/test_usecases.py:35-38]()

### Test Fixtures and Cleanup

**Session Management**:
```python
def teardown_method(self):
    __sessions__.close()
```

**Clean Directory Operations**:
```python
@pytest.mark.usefixtures("cleandir")
def test_file_operations(self):
    # Test runs in temporary directory
```

**Mock Input Handling**:
```python
if sys.version_info <= (3, 0):
    in_fct = 'builtins.raw_input'
else:
    in_fct = 'builtins.input'
with mock.patch(in_fct, return_value='y'):
    # Simulate user input
```

Sources: [tests/modules/test_apk.py:23-24](), [tests/test_usecases.py:34](), [tests/test_usecases.py:44-49]()

## Running Tests and Best Practices

### Test Execution

Tests are typically run using pytest with various options:

```bash
# Run all tests
pytest

# Run specific test file  
pytest tests/modules/test_pe.py

# Run with coverage
pytest --cov=viper

# Run with verbose output
pytest -v
```

### Python Version Compatibility

The test suite includes conditional execution based on Python version:

```python
@pytest.mark.skipif(sys.version_info >= (3, 0), reason="requires python2")
@pytest.mark.skipif(sys.version_info < (3, 3), reason="requires at least python3.3")
```

Tests explicitly handle Python 2/3 differences in:
- Unicode string handling
- Input function names (`raw_input` vs `input`)
- Exception handling patterns
- Import statement compatibility

Sources: [tests/test_usecases.py:59-64](), [tests/test_usecases.py:85-90](), [tests/core/ui/test_console.py:31-34]()

### Best Practices for Test Development

1. **Use descriptive test names** that clearly indicate what is being tested
2. **Parametrize tests** for multiple input scenarios rather than duplicating code
3. **Clean up sessions** in teardown methods to prevent test interference  
4. **Mock external dependencies** to ensure tests are isolated and repeatable
5. **Validate both output and behavior** using assertion patterns and output capture
6. **Handle platform differences** with appropriate skip conditions
7. **Use fixtures** for shared test data and cleanup operations

Sources: [tests/core/ui/test_commands.py:30-31](), [tests/modules/test_apk.py:23-24](), [tests/test_usecases.py:44-49]()

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [setup.py](setup.py)
- [tox.ini](tox.ini)
- [viper/common/autorun.py](viper/common/autorun.py)
- [viper/core/storage.py](viper/core/storage.py)

</details>



This document covers the build system, packaging, and distribution process for the Viper framework. It explains how the project is structured for distribution, the automated build pipeline, testing infrastructure, and the process for releasing new versions to PyPI.

For information about setting up a development environment, see [Development Setup](#6.1). For testing methodologies and frameworks, see [Testing](#6.3).

## Package Structure and Setup

Viper uses Python's standard `setuptools` packaging system defined in `setup.py`. The package is distributed as `viper-framework` on PyPI and provides a console entry point for the main application.

```mermaid
graph TB
    subgraph "Package Definition"
        SETUP_PY["setup.py<br/>Package Configuration"]
        VERSION_FILE["viper/common/version.py<br/>__version__"]
        MANIFEST["MANIFEST.in<br/>File Inclusion Rules"]
    end
    
    subgraph "Package Content"
        VIPER_PKG["viper/ Package<br/>get_packages()"]
        PKG_DATA["Package Data<br/>get_package_data()"]
        ENTRY_POINTS["Console Scripts<br/>viper = viper.core.ui.main:main"]
    end
    
    subgraph "Dependencies"
        INSTALL_REQS["install_requires<br/>Core Dependencies"]
        TEST_REQS["tests_require<br/>Testing Dependencies"]
        SYS_DEPS["System Dependencies<br/>External Tools"]
    end
    
    subgraph "Distribution Files"
        CONF_SAMPLE["viper.conf.sample"]
        SETTINGS_SAMPLE["settings_local.py.sample"]
        YARA_RULES["data/yara/ Rules"]
        PEID_SIGS["data/peid/ Signatures"]
    end
    
    SETUP_PY --> VERSION_FILE
    SETUP_PY --> VIPER_PKG
    SETUP_PY --> PKG_DATA
    SETUP_PY --> ENTRY_POINTS
    SETUP_PY --> INSTALL_REQS
    SETUP_PY --> TEST_REQS
    
    MANIFEST --> CONF_SAMPLE
    MANIFEST --> SETTINGS_SAMPLE
    MANIFEST --> YARA_RULES
    MANIFEST --> PEID_SIGS
    
    PKG_DATA --> CONF_SAMPLE
    PKG_DATA --> YARA_RULES
    PKG_DATA --> PEID_SIGS
```

The `setup.py` file defines the package using two key helper functions:

- `get_packages()` - Recursively finds all Python packages by looking for `__init__.py` files
- `get_package_data()` - Collects non-Python files that should be included in the distribution

**Core Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `python-magic` | 0.4.18 | File type detection |
| `requests[socks]` | 2.24.0 | HTTP requests with SOCKS support |
| `requests-cache` | 0.5.2 | HTTP request caching |
| `sqlalchemy` | 1.3.13 | Database ORM |
| `terminaltables` | 3.1.0 | Console table formatting |
| `pydeep` | 0.4 | ssdeep fuzzy hashing |
| `rarfile` | 3.1 | RAR archive support |

Sources: [setup.py:1-87](), [MANIFEST.in:1-13]()

## Build System

The build system provides multiple entry points for creating distribution packages and managing releases:

```mermaid
graph LR
    subgraph "Build Tools"
        MAKE["Makefile<br/>Build Automation"]
        SETUPTOOLS["setuptools<br/>Python Packaging"]
        TWINE["twine<br/>PyPI Upload"]
    end
    
    subgraph "Build Targets"
        CLEAN["make clean<br/>rm -rf build/ dist/ *.egg-info/"]
        DIST["make dist<br/>python3 setup.py sdist bdist_wheel"]
        TEST_UPLOAD["make test-upload<br/>twine upload --repository-url test.pypi.org"]
        UPLOAD["make upload<br/>twine upload dist/*"]
    end
    
    subgraph "Artifacts"
        SOURCE_DIST["Source Distribution<br/>*.tar.gz"]
        WHEEL_DIST["Wheel Distribution<br/>*.whl"]
        EGG_INFO["Package Metadata<br/>*.egg-info/"]
    end
    
    MAKE --> CLEAN
    MAKE --> DIST
    MAKE --> TEST_UPLOAD
    MAKE --> UPLOAD
    
    DIST --> SOURCE_DIST
    DIST --> WHEEL_DIST
    DIST --> EGG_INFO
    
    TEST_UPLOAD --> SOURCE_DIST
    TEST_UPLOAD --> WHEEL_DIST
    UPLOAD --> SOURCE_DIST
    UPLOAD --> WHEEL_DIST
```

**Build Commands:**

- `make clean` - Removes build artifacts and temporary files
- `make dist` - Creates both source distribution (`.tar.gz`) and wheel (`.whl`) packages
- `make test-upload` - Uploads packages to TestPyPI for validation
- `make upload` - Uploads packages to production PyPI

The distribution process uses `bdist_wheel` to create universal wheels that work across different platforms, and `sdist` to create source distributions for maximum compatibility.

Sources: [Makefile:1-14](), [setup.py:40-54]()

## Testing and Quality Assurance

Viper uses `tox` for testing across multiple Python versions and `flake8` for code quality enforcement:

```mermaid
graph TB
    subgraph "Testing Matrix"
        TOX["tox.ini<br/>Test Configuration"]
        PY_VERSIONS["Python Versions<br/>3.4, 3.5, 3.6, 3.7"]
        PEP8_ENV["pep8 Environment<br/>flake8 Linting"]
    end
    
    subgraph "Test Environment Setup"
        DEPS["Test Dependencies<br/>pytest, pytest-cov, mock"]
        ENV_VARS["Environment Variables<br/>HOME = {toxworkdir}"]
        EXTERNALS["External Tools<br/>git, bash, rm"]
    end
    
    subgraph "Test Execution Flow"
        GIT_SUBMOD["git submodule sync<br/>git submodule update --init"]
        CLEAN_VIPER["rm -rf {toxworkdir}/.viper"]
        UPDATE_MODS["echo 'update-modules' | viper"]
        VIPER_TEST["echo 'exit' | viper"]
        PYTEST["pytest {posargs}"]
        CLEANUP["rm -rf {toxworkdir}/.viper"]
    end
    
    subgraph "Quality Checks"
        FLAKE8["flake8 . viper<br/>max-line-length = 400"]
        EXCLUSIONS["Exclude Patterns<br/>.tox, .git, __pycache__, tests"]
    end
    
    TOX --> PY_VERSIONS
    TOX --> PEP8_ENV
    TOX --> DEPS
    TOX --> ENV_VARS
    
    DEPS --> GIT_SUBMOD
    GIT_SUBMOD --> CLEAN_VIPER
    CLEAN_VIPER --> UPDATE_MODS
    UPDATE_MODS --> VIPER_TEST
    VIPER_TEST --> PYTEST
    PYTEST --> CLEANUP
    
    PEP8_ENV --> FLAKE8
    FLAKE8 --> EXCLUSIONS
```

**Test Configuration:**

The `tox.ini` file defines test environments for Python 3.4 through 3.7, with each environment executing:

1. Git submodule synchronization and updates
2. Viper environment cleanup
3. Module updates via Viper console
4. Basic Viper functionality test
5. Full pytest test suite execution
6. Environment cleanup

**Code Quality Standards:**

- Maximum line length: 400 characters
- PEP8 compliance via `flake8`
- Exclusion of build artifacts, cache directories, and test fixtures from linting

Sources: [tox.ini:1-68]()

## Continuous Integration

Travis CI provides automated testing and validation for every commit and pull request:

```mermaid
graph TB
    subgraph "CI Environment"
        TRAVIS["Travis CI<br/>Ubuntu Bionic"]
        MATRIX["Python Matrix<br/>3.6, 3.6-dev, 3.7, 3.7-dev, 3.8, 3.8-dev"]
        CACHE["pip Cache<br/>Dependency Caching"]
    end
    
    subgraph "System Dependencies"
        APT_UPDATE["sudo apt-get update -qq"]
        SYS_PACKAGES["System Packages<br/>gcc, libssl-dev, swig, ssdeep, etc."]
        CLAMAV_SETUP["ClamAV Configuration<br/>freshclam, daemon restart"]
    end
    
    subgraph "Installation Phase"
        TOX_TRAVIS["pip install -U tox-travis"]
        PIP_INSTALL["pip install -e ."]
        MOD_UPDATE["echo 'update-modules' | viper"]
        SERVICE_CHECK["ClamAV Service Status Check"]
    end
    
    subgraph "Testing Phase"
        VIPER_TEST["echo 'exit' | viper<br/>Basic Functionality"]
        TOX_RUN["tox<br/>Full Test Suite"]
        PEP8_CHECK["tox -e pep8<br/>Code Quality"]
    end
    
    TRAVIS --> MATRIX
    TRAVIS --> CACHE
    
    MATRIX --> APT_UPDATE
    APT_UPDATE --> SYS_PACKAGES
    SYS_PACKAGES --> CLAMAV_SETUP
    
    CLAMAV_SETUP --> TOX_TRAVIS
    TOX_TRAVIS --> PIP_INSTALL
    PIP_INSTALL --> MOD_UPDATE
    MOD_UPDATE --> SERVICE_CHECK
    
    SERVICE_CHECK --> VIPER_TEST
    VIPER_TEST --> TOX_RUN
    TOX_RUN --> PEP8_CHECK
```

**Required System Dependencies:**

The CI pipeline installs essential system packages required for Viper's functionality:

| Package | Purpose |
|---------|---------|
| `gcc` | C compiler for native extensions |
| `libssl-dev` | SSL/TLS development headers |
| `swig` | Interface generator for C/C++ |
| `ssdeep` | Fuzzy hashing library |
| `libfuzzy-dev` | Fuzzy hashing development headers |
| `p7zip-full` | Archive extraction |
| `unrar` | RAR archive support |
| `clamav-daemon` | Antivirus engine |
| `tor` | Tor network client |

**ClamAV Integration:**

The CI pipeline specifically handles ClamAV setup:
1. Stops `clamav-freshclam` service
2. Updates virus definitions with `freshclam`
3. Restarts services and verifies status

Sources: [.travis.yml:1-37]()

## Distribution Process

The distribution process follows Python packaging best practices for uploading to PyPI:

### Version Management

Version information is centralized in `viper/common/version.py` and imported by `setup.py`. This ensures consistency across the codebase and simplifies version bumping for releases.

### Package Metadata

The `setup.py` file defines comprehensive package metadata:

```python
# Key metadata from setup.py
name="viper-framework"
author="Claudio Guarnieri"
author_email="nex@nex.sx"
description="Binary Analysis & Management Framework"
url="http://viper.li"
license="BSD 3-Clause"
```

### PyPI Classification

The package is classified with appropriate PyPI tropes:

- **Topic:** Security
- **License:** BSD License
- **Programming Language:** Python 3 (3.4, 3.5, 3.6, 3.7)
- **Operating System:** POSIX :: Linux
- **Keywords:** binary analysis management malware research

### Console Entry Points

The package provides a single console entry point:
- `viper = viper.core.ui.main:main` - Main console interface

This allows users to run `viper` directly from the command line after installation.

Sources: [setup.py:40-86](), [viper/common/version.py]()

## File Inclusion and Distribution Content

The `MANIFEST.in` file controls which additional files are included in the distribution package beyond Python source code:

**Included Files:**
- `LICENSE` - BSD 3-Clause license
- `README.rst`, `README.md` - Documentation
- `CHANGELOG` - Version history
- `requirements*.txt` - Dependency specifications
- `viper.conf.sample` - Configuration template
- `settings_local.py.sample` - Web interface settings template

**Included Directories:**
- `data/peid/` - PE identifier signatures
- `data/yara/` - YARA rule collections

**Excluded Files:**
- `__pycache__/` directories
- `*.pyc`, `*.pyo` compiled Python files

This ensures that users receive all necessary configuration templates, rule sets, and documentation while excluding unnecessary build artifacts.

Sources: [MANIFEST.in:1-13]()

## Integration with Development Workflow

The build and distribution system integrates with the development workflow through several mechanisms:

### Automated Module Updates

Both the CI pipeline and local testing include automatic module updates via the `update-modules` command, ensuring that the latest analysis modules are available during testing.

### Development Installation

The setup configuration supports development installation (`pip install -e .`) which creates an editable installation that reflects code changes immediately without requiring reinstallation.

### Quality Gates

The distribution process includes multiple quality gates:
1. Unit tests via `pytest`
2. Code style validation via `flake8`
3. Multi-version compatibility via `tox`
4. CI validation on every commit

This ensures that only well-tested, properly formatted code reaches distribution channels.

Sources: [.travis.yml:28](), [tox.ini:33-34]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
- [viper/common/colors.py](viper/common/colors.py)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/analysis.py](viper/core/ui/cmd/analysis.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/notes.py](viper/core/ui/cmd/notes.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)
- [viper/data/viper.conf.sample](viper/data/viper.conf.sample)
- [viper/data/yara/rats.yara](viper/data/yara/rats.yara)

</details>



This section provides comprehensive technical reference documentation for the Viper framework's core systems, configuration options, and API interfaces. The reference material is organized to support developers, administrators, and advanced users who need detailed information about specific framework components.

For installation and setup guidance, see [Getting Started](#2). For development tutorials and module creation, see [Development Guide](#6).

## Reference Overview

The Viper framework's reference documentation covers four main areas of technical detail:

- **Configuration Reference** - All configuration file options, environment variables, and runtime settings
- **Command Reference** - Complete documentation for built-in commands and their parameters  
- **Module Reference** - API documentation for analysis modules and their interfaces
- **Documentation System** - Information about the documentation build and contribution process

## Configuration System Architecture

The configuration system provides a hierarchical approach to managing settings across the framework:

```mermaid
graph TD
    ConfigFile["/etc/viper/viper.conf<br/>~/.viper/viper.conf<br/>./viper.conf"] --> ConfigParser["ConfigParser"]
    ConfigSample["viper/data/viper.conf.sample"] --> ConfigFile
    
    ConfigParser --> ConfigObject["__config__<br/>Config()"]
    ConfigObject --> CoreSections["Core Sections"]
    ConfigObject --> ModuleSections["Module Sections"]
    
    CoreSections --> Paths["[paths]<br/>storage_path<br/>module_path"]
    CoreSections --> Database["[database]<br/>connection"]
    CoreSections --> WebSettings["[web]<br/>host, port, tls"]
    CoreSections --> HttpClient["[http_client]<br/>proxies, tls_verify"]
    
    ModuleSections --> VirusTotal["[virustotal]<br/>virustotal_key"]
    ModuleSections --> MISP["[misp]<br/>misp_url, misp_key"]
    ModuleSections --> ModuleConfig["[module_name]<br/>module-specific settings"]
    
    ConfigObject --> ParseHttpClient["parse_http_client()"]
    ParseHttpClient --> RequestsConfig["requests library config<br/>proxies, verify, cert"]
```

Sources: [viper/core/config.py:1-190](), [viper/data/viper.conf.sample:1-260]()

## Command System Architecture

The command system uses dynamic loading to register built-in commands and provide a consistent interface:

```mermaid
graph TD
    CmdDirectory["viper/core/ui/cmd/<br/>*.py files"] --> PluginLoader["load_commands()"]
    
    PluginLoader --> CommandClasses["Command Classes"]
    CommandClasses --> AbstractCommand["Command<br/>abstract base class"]
    
    CommandClasses --> HelpCmd["Help<br/>cmd='help'"]
    CommandClasses --> AboutCmd["About<br/>cmd='about'"]
    CommandClasses --> AnalysisCmd["Analysis<br/>cmd='analysis'"]
    CommandClasses --> NotesCmd["Notes<br/>cmd='notes'"]
    CommandClasses --> UpdateModulesCmd["UpdateModules<br/>cmd='update-modules'"]
    
    AbstractCommand --> CommandInterface["cmd: str<br/>description: str<br/>run(): method<br/>parser: ArgumentParser"]
    
    PluginLoader --> CommandRegistry["plugins dict<br/>{cmd_name: {obj, description, parser_args}}"]
    CommandRegistry --> ConsoleDispatch["Console command dispatch"]
```

Sources: [viper/core/plugins.py:19-51](), [viper/core/ui/cmd/help.py:1-47](), [viper/core/ui/cmd/about.py:1-54]()

## Module System Architecture  

The analysis module system provides extensible functionality through a plugin architecture:

```mermaid
graph TD
    ModulePath["~/.viper/modules/<br/>community modules"] --> ModuleLoader["load_modules()"]
    UpdateModules["update-modules command"] --> GitClone["git clone viper-modules"]
    GitClone --> ModulePath
    
    ModuleLoader --> ModuleClasses["Module Classes"]
    ModuleClasses --> AbstractModule["Module<br/>abstract base class"]
    
    ModuleClasses --> LiefModule["lief - Binary Analysis"]
    ModuleClasses --> OfficeModule["office - Document Analysis"] 
    ModuleClasses --> PeModule["pe - PE32 Analysis"]
    ModuleClasses --> YaraModule["yarascan - Pattern Matching"]
    
    AbstractModule --> ModuleInterface["cmd: str<br/>description: str<br/>categories: list<br/>run(): method<br/>parser: ArgumentParser"]
    
    ModuleLoader --> ModuleRegistry["__modules__ dict<br/>{cmd_name: {obj, description, categories}}"]
    ModuleRegistry --> ConsoleDispatch["Console module dispatch"]
    
    ModuleInterface --> SessionAccess["__sessions__.current.file<br/>path, name, hashes"]
    ModuleInterface --> DatabaseAccess["Database().find()<br/>store analysis results"]
```

Sources: [viper/core/plugins.py:53-91](), [viper/core/ui/cmd/update-modules.py:1-60]()

## Version and System Information

The framework provides version tracking and system information through dedicated components:

```mermaid
graph TD
    VersionModule["viper/common/version.py"] --> VersionInfo["__version_info__<br/>__version__"]
    VersionInfo --> AboutCommand["About command"]
    
    AboutCommand --> SystemInfo["System Information Display"]
    SystemInfo --> ViperVersion["Viper Version: 2.0-rc11"]
    SystemInfo --> PythonVersion["Python Version"]
    SystemInfo --> ConfigPath["Configuration File Path"]
    SystemInfo --> ProjectInfo["Active Project"]
    SystemInfo --> StoragePath["Storage Path"]
    SystemInfo --> ModulePath["Module Path"] 
    SystemInfo --> DatabasePath["Database Path"]
    
    ConfigSystem["__config__"] --> AboutCommand
    ProjectSystem["__project__"] --> AboutCommand
    DatabaseSystem["Database()"] --> AboutCommand
```

Sources: [viper/common/version.py:1-12](), [viper/core/ui/cmd/about.py:1-54]()

## Reference Documentation Structure

The technical reference is organized into focused subsections that address specific user needs:

| Section | Purpose | Target Audience |
|---------|---------|-----------------|
| Configuration Reference | Complete `viper.conf` options and environment settings | System administrators, deployment engineers |
| Command Reference | All built-in commands with syntax and examples | End users, automation developers |
| Module Reference | Analysis module APIs and development interfaces | Module developers, integration developers |
| Documentation System | Documentation build process and contribution guidelines | Documentation contributors |

Each reference section provides:
- Complete parameter listings with data types and defaults
- Usage examples and common patterns
- Cross-references to related functionality
- Code entity mappings for programmatic access

Sources: [docs/source/usage/commands.rst:1-695](), [docs/source/customize/index.rst:1-262]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/core/test_config.py](tests/core/test_config.py)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)

</details>



This document provides a complete reference for all configuration options available in the Viper framework. It covers the configuration file format, available sections and options, default values, and how configuration is loaded and accessed throughout the system.

For information about initial setup and basic configuration, see [Configuration](#2.2). For details about web interface specific settings, see [Web Interface](#4.2).

## Configuration System Overview

Viper uses an INI-style configuration system managed by the `Config` class. Configuration is loaded from `viper.conf` files and made available throughout the application as a global singleton instance.

```mermaid
graph TB
    subgraph "Configuration File Search Path"
        CWD["./viper.conf<br/>(Current Directory)"]
        USER["~/.viper/viper.conf<br/>(User Home)"]
        SYSTEM["/etc/viper/viper.conf<br/>(System Global)"]
        SAMPLE["viper.conf.sample<br/>(Package Default)"]
    end
    
    subgraph "Config Class Processing"
        CONFIGPARSER["ConfigParser<br/>(Python stdlib)"]
        SECTIONS["Section Parsing<br/>config.sections()"]
        ATTRIBUTES["Dynamic Attributes<br/>setattr()"]
        DICTIONARY["Dictionary Objects<br/>viper.common.objects"]
    end
    
    subgraph "Runtime Access"
        GLOBAL_CONFIG["__config__<br/>(Global Instance)"]
        SECTION_ACCESS["cfg.paths<br/>cfg.modules<br/>cfg.http_client"]
        HTTP_PARSER["parse_http_client()<br/>(Special Handler)"]
    end
    
    CWD -->|"Priority 1"| CONFIGPARSER
    USER -->|"Priority 2"| CONFIGPARSER
    SYSTEM -->|"Priority 3"| CONFIGPARSER
    SAMPLE -->|"Fallback"| CONFIGPARSER
    
    CONFIGPARSER --> SECTIONS
    SECTIONS --> ATTRIBUTES
    ATTRIBUTES --> DICTIONARY
    
    DICTIONARY --> GLOBAL_CONFIG
    GLOBAL_CONFIG --> SECTION_ACCESS
    GLOBAL_CONFIG --> HTTP_PARSER
```

Sources: [viper/core/config.py:16-186]()

## Configuration File Loading

The configuration system searches for `viper.conf` files in the following order of priority:

| Priority | Path | Description |
|----------|------|-------------|
| 1 | `./viper.conf` | Current working directory |
| 2 | `~/.viper/viper.conf` | User home directory |
| 3 | `/etc/viper/viper.conf` | System-wide configuration |
| Fallback | Package sample | Created automatically if none exist |

```mermaid
flowchart TD
    START["Config.__init__()"] --> CHECK_ARG{"cfg parameter<br/>provided?"}
    CHECK_ARG -->|"Yes"| USE_ARG["Use provided<br/>config path"]
    CHECK_ARG -->|"No"| SEARCH_PATHS["Search standard<br/>config paths"]
    
    SEARCH_PATHS --> CWD_CHECK{"./viper.conf<br/>exists?"}
    CWD_CHECK -->|"Yes"| USE_CWD["Use ./viper.conf"]
    CWD_CHECK -->|"No"| HOME_CHECK{"~/.viper/viper.conf<br/>exists?"}
    
    HOME_CHECK -->|"Yes"| USE_HOME["Use ~/.viper/viper.conf"]
    HOME_CHECK -->|"No"| SYS_CHECK{"/etc/viper/viper.conf<br/>exists?"}
    
    SYS_CHECK -->|"Yes"| USE_SYS["Use /etc/viper/viper.conf"]
    SYS_CHECK -->|"No"| CREATE_DEFAULT["Create ~/.viper/<br/>directory and<br/>copy sample config"]
    
    USE_ARG --> PARSE_CONFIG["ConfigParser.read()"]
    USE_CWD --> PARSE_CONFIG
    USE_HOME --> PARSE_CONFIG
    USE_SYS --> PARSE_CONFIG
    CREATE_DEFAULT --> PARSE_CONFIG
    
    PARSE_CONFIG --> CREATE_ATTRIBUTES["Create section<br/>attributes with<br/>Dictionary objects"]
```

Sources: [viper/core/config.py:18-54]()

## Configuration File Format

Viper uses standard INI file format with sections and key-value pairs:

```ini
[section_name]
option_name = value
boolean_option = true
integer_option = 42
string_option = some text
```

### Value Type Parsing

The configuration parser automatically detects and converts value types:

| Type | Detection Logic | Example |
|------|----------------|---------|
| Boolean | Values like `true`, `false`, `1`, `0` | `store_output = true` |
| Integer | Numeric values | `max_results = 100` |
| String | All other values | `api_key = your_key_here` |

Sources: [viper/core/config.py:58-72]()

## Core Configuration Sections

### [paths] Section

Controls file system paths used by Viper:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `module_path` | String | `~/.viper` | Directory for external modules |

The module path is automatically created if it doesn't exist and is used by the plugin system to load external modules.

Sources: [viper/core/config.py:74-78](), [viper/core/plugins.py:54-55]()

### [modules] Section

Global settings for analysis modules:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `store_output` | Boolean | `true` | Whether modules should store their output |

Sources: [tests/core/test_config.py:19]()

### [http_client] Section

Global HTTP client configuration for all modules that make external requests:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `https_proxy` | String | `None` | HTTPS proxy URL |
| `no_proxy` | String | `None` | Comma-separated list of hosts to bypass proxy |
| `tls_verify` | Boolean | `true` | Enable TLS certificate verification |
| `tls_ca_bundle` | String | `None` | Path to custom CA bundle file |
| `tls_client_cert` | String | `None` | Path to client certificate file |

The HTTP client configuration supports both global and module-specific overrides through the `parse_http_client()` method.

```mermaid
graph TD
    subgraph "HTTP Client Configuration Processing"
        GLOBAL_CONFIG["Global [http_client]<br/>Section"]
        MODULE_CONFIG["Module-specific<br/>Section Override"]
        PARSER["parse_http_client()<br/>Method"]
    end
    
    subgraph "Processed Values"
        PROXIES["proxies<br/>{http, https, no}"]
        VERIFY["verify<br/>bool or path"]
        CERT["cert<br/>path string"]
    end
    
    subgraph "Usage in Modules"
        REQUESTS["requests.Session<br/>configuration"]
        HTTP_CALLS["External API<br/>calls"]
    end
    
    GLOBAL_CONFIG --> PARSER
    MODULE_CONFIG --> PARSER
    PARSER --> PROXIES
    PARSER --> VERIFY
    PARSER --> CERT
    
    PROXIES --> REQUESTS
    VERIFY --> REQUESTS
    CERT --> REQUESTS
    REQUESTS --> HTTP_CALLS
```

Sources: [viper/core/config.py:80-169](), [tests/core/test_config.py:52-142]()

## Module-Specific Configuration Sections

Many analysis modules have their own configuration sections for API keys, endpoints, and module-specific settings:

### Common Module Configuration Patterns

| Section Pattern | Purpose | Example Options |
|----------------|---------|----------------|
| `[service_name]` | External service integration | `api_key`, `base_url`, `timeout` |
| `[tool_name]` | External tool configuration | `binary_path`, `arguments` |
| `[format_name]` | File format analysis | `enabled`, `deep_scan` |

Module sections can inherit HTTP client settings by calling `cfg.parse_http_client(section=cfg.module_name)`.

Sources: [tests/core/test_config.py:42-50](), [tests/core/test_config.py:97-142]()

## Configuration Access in Code

### Global Configuration Instance

Configuration is accessed throughout the codebase via the global `__config__` instance:

```python
from viper.core.config import __config__
cfg = __config__
```

### Section Access Pattern

Configuration sections are accessed as object attributes:

```python
# Access paths section
module_path = cfg.paths.module_path

# Access http_client section  
proxy_settings = cfg.http_client.https_proxy

# Access module-specific section
api_key = cfg.virustotal.api_key
```

### Error Handling

The `Config` class provides graceful handling for missing sections:

```python
def __getattr__(self, attr):
    log.warning("The section {} is missing in the config file.".format(attr))
    return None
```

This allows modules to check for configuration availability without causing exceptions.

Sources: [viper/core/config.py:181-183](), [viper/core/plugins.py:16](), [viper/core/ui/cmd/about.py:38-46]()

## HTTP Client Configuration Details

The HTTP client configuration system provides sophisticated proxy and TLS handling:

```mermaid
graph LR
    subgraph "Configuration Priority"
        GLOBAL["Global<br/>[http_client]"]
        SECTION["Module Section<br/>[module_name]"]
    end
    
    subgraph "Processing Logic"
        PROXY_LOGIC["Proxy Logic<br/>None/False/URL"]
        TLS_LOGIC["TLS Logic<br/>verify + ca_bundle"]
        CERT_LOGIC["Client Cert<br/>Logic"]
    end
    
    subgraph "Output"
        PROXIES_DICT["proxies = {<br/>http: url,<br/>https: url,<br/>no: hosts<br/>}"]
        VERIFY_VALUE["verify = bool<br/>or ca_bundle_path"]
        CERT_VALUE["cert = cert_path"]
    end
    
    GLOBAL --> PROXY_LOGIC
    SECTION --> PROXY_LOGIC
    GLOBAL --> TLS_LOGIC
    SECTION --> TLS_LOGIC
    GLOBAL --> CERT_LOGIC
    SECTION --> CERT_LOGIC
    
    PROXY_LOGIC --> PROXIES_DICT
    TLS_LOGIC --> VERIFY_VALUE
    CERT_LOGIC --> CERT_VALUE
```

### Proxy Configuration Logic

| Global Setting | Module Setting | Result |
|---------------|----------------|--------|
| `None` | `None` | Use environment variables or no proxy |
| `URL` | `None` | Use global proxy |
| `URL` | `False` | Disable proxy for this module |
| `URL` | `Different URL` | Use module-specific proxy |

### TLS Configuration Logic

| Setting | Value | Result |
|---------|--------|--------|
| `tls_verify` | `true` | Enable certificate verification |
| `tls_verify` | `false` | Disable certificate verification |
| `tls_ca_bundle` | `path` | Use custom CA bundle file |
| `tls_client_cert` | `path` | Use client certificate |

Sources: [viper/core/config.py:80-169]()

## Configuration Integration Points

### Plugin System Integration

The configuration system integrates tightly with the plugin loading system:

```python
# Module path configuration
sys.path.insert(0, cfg.paths.module_path)
```

### Command System Integration

Built-in commands access configuration for various purposes:

- **about command**: Displays configuration file location and paths
- **update-modules command**: Uses module path for downloading external modules

### Project System Integration

Configuration provides default paths that are used when creating new projects and managing file storage.

Sources: [viper/core/plugins.py:54-55](), [viper/core/ui/cmd/about.py:38-51](), [viper/core/ui/cmd/update-modules.py:26-27]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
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



This document provides a comprehensive alphabetical reference of all built-in commands available in Viper's console interface. These commands form the core interaction layer for managing files, sessions, projects, and analysis results within Viper.

For information about creating custom analysis modules, see [Module Reference](#7.3). For configuration options that affect command behavior, see [Configuration Reference](#7.1).

## Command System Architecture

Viper's command system is built on a plugin-based architecture where commands are dynamically loaded at startup and dispatched through a central console system.

### Command Loading and Execution Flow

```mermaid
flowchart TD
    Console["Console.__init__()"] --> Commands["Commands.__init__()"]
    Commands --> LoadCommands["load_commands()"]
    LoadCommands --> ScanCmdDir["Scan viper/core/ui/cmd/"]
    ScanCmdDir --> CommandClasses["Command Class Files"]
    
    UserInput["User Input"] --> Parse["Console.parse()"]
    Parse --> Dispatch["Command Dispatch"]
    Dispatch --> CheckBuiltin{"root in self.cmd.commands?"}
    CheckBuiltin -->|Yes| ExecuteCmd["self.cmd.commands[root]['obj'](*args)"]
    CheckBuiltin -->|No| CheckModule{"root in __modules__?"}
    CheckModule -->|Yes| ExecuteModule["Execute Module"]
    CheckModule -->|No| NotRecognized["Command not recognized"]
    
    ExecuteCmd --> Session["Access __sessions__"]
    ExecuteCmd --> Database["Access Database()"]
    ExecuteCmd --> Project["Access __project__"]
```

Sources: [viper/core/ui/commands.py:12-15](), [viper/core/ui/console.py:304-331](), [viper/core/plugins.py:5]()

### Command Class Structure

```mermaid
classDiagram
    class Command {
        <<abstract>>
        +cmd: str
        +description: str
        +parser: ArgumentParser
        +run(*args): void
        +log(type, data): void
    }
    
    class Analysis {
        +cmd = "analysis"
        +description = "View the stored analysis"
        +run(*args): void
    }
    
    class Notes {
        +cmd = "notes"  
        +description = "View, add and edit notes"
        +run(*args): void
    }
    
    class Commands {
        +commands: dict
        +__init__(): void
    }
    
    Command <|-- Analysis
    Command <|-- Notes
    Commands --> Command : loads via load_commands()
```

Sources: [viper/common/abstracts.py](), [viper/core/ui/cmd/analysis.py:13-19](), [viper/core/ui/cmd/notes.py:14-20]()

### Command Integration with Core Systems

```mermaid
flowchart LR
    CommandExecution["Command Execution"] --> Sessions["__sessions__"]
    CommandExecution --> Database["Database()"]
    CommandExecution --> Project["__project__"]
    CommandExecution --> Config["__config__"]
    
    Sessions --> CurrentFile["current.file"]
    Sessions --> MispEvent["current.misp_event"]
    
    Database --> Malware["Malware table"]
    Database --> Tags["Tag table"]
    Database --> Notes["Note table"]
    Database --> Analysis["Analysis table"]
    
    Project --> ProjectPath["project.path"]
    Project --> Storage["binaries/ storage"]
```

Sources: [viper/core/session.py](), [viper/core/database.py:191-226](), [viper/core/project.py:17-75]()

## Core Command Categories

Viper's built-in commands can be categorized into several functional groups:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Session Management** | `open`, `close`, `sessions`, `info` | File and session lifecycle |
| **File Management** | `store`, `delete`, `export`, `copy`, `rename` | Repository operations |
| **Search & Discovery** | `find`, `stats` | Locating and analyzing files |
| **Metadata & Analysis** | `tags`, `notes`, `analysis`, `parent` | Enrichment and results |
| **Project Management** | `projects` | Workspace isolation |
| **System Operations** | `help`, `about`, `clear`, `new`, `update-modules` | Utility functions |

## Alphabetical Command Reference

### about

**Description:** Show information about this Viper instance including version details and configuration paths.

**Usage:** `about`

**Arguments:** None

**Example:**
```
viper > about
+----------------+-------------------------------------------------+
| About          |                                                 |
+----------------+-------------------------------------------------+
| Viper Version  | 2.0-dev                                         |
| Python Version | 3.6.5                                           |
| Homepage       | https://viper.li                                |
| Issue Tracker  | https://github.com/viper-framework/viper/issues |
+----------------+-------------------------------------------------+
```

Sources: [docs/source/usage/commands.rst:39-62]()

### analysis

**Description:** View, manage and delete stored analysis results from executed modules.

**Usage:** `analysis [options]`

**Arguments:**
- `-l, --list` - List all module results available for the current file
- `-v ANALYSIS_ID, --view ANALYSIS_ID` - View the specified analysis
- `-d ANALYSIS_ID, --delete ANALYSIS_ID` - Delete an existing analysis

**Requirements:** An open session is required for this command.

**Example:**
```
viper sample.exe > analysis -l
+----+--------------+----------------------------+
| ID | Cmd Line     | Saved On (UTC)             |
+----+--------------+----------------------------+
| 1  | yara scan -t | 2018-09-04 13:23:09.250948 |
| 2  | triage       | 2018-09-04 13:23:09.285285 |
+----+--------------+----------------------------+

viper sample.exe > analysis -v 1
[*] Cmd Line: yara scan -t
[*] Searching for patterns...
```

**Database Integration:** Results are stored in the `Analysis` table linked to malware samples via the association table.

Sources: [viper/core/ui/cmd/analysis.py:13-77](), [viper/core/database.py:167-189](), [docs/source/usage/commands.rst:64-120]()

### clear

**Description:** Clear the console screen.

**Usage:** `clear`

**Arguments:** None

Sources: [docs/source/usage/commands.rst:121-125]()

### close

**Description:** Close the current session while keeping it available in session history for later reopening.

**Usage:** `close`

**Arguments:** None

**Example:**
```
viper sample.exe > close
viper >
```

Sources: [docs/source/usage/commands.rst:127-131]()

### copy

**Description:** Copy the currently opened file(s) to another project, optionally including associated metadata.

**Usage:** `copy [options] project`

**Arguments:**
- `project` - Target project name (required)
- `-d, --delete` - Delete original file(s) after copy (move operation)
- `--no-analysis` - Do not copy analysis details
- `--no-notes` - Do not copy notes
- `--no-tags` - Do not copy tags
- `-c, --children` - Also copy all children files recursively

**Requirements:** An open session is required.

**Example:**
```
viper sample.exe > copy -d target_project
[+] Copied: e2c94230decedbf4174ac3e35c6160a4c9324862c37cf45124920e63627624c1 (sample.exe)
[*] Deleted: e2c94230decedbf4174ac3e35c6160a4c9324862c37cf45124920e63627624c1
[+] Successfully copied sample(s)
```

Sources: [docs/source/usage/commands.rst:133-165]()

### delete

**Description:** Remove the currently opened file from the local repository permanently.

**Usage:** `delete`

**Arguments:** None

**Requirements:** An open session is required.

**Example:**
```
viper sample.exe > delete
Are you sure you want to delete this binary? Can't be reverted! [y/n] y
[+] File deleted
viper >
```

**Warning:** This operation cannot be undone.

Sources: [docs/source/usage/commands.rst:167-176]()

### exit / quit

**Description:** Exit the Viper console.

**Usage:** `exit` or `quit`

**Arguments:** None

Sources: [docs/source/usage/commands.rst:178-182]()

### export

**Description:** Export the currently opened file to a specified path or archive.

**Usage:** `export [options] value`

**Arguments:**
- `value` - Output path or archive name (required)
- `-z, --zip` - Export session in a zip archive (no password support)
- `-7, --sevenzip` - Export session in a 7z archive (password support available)
- `-p, --password` - Protect archive with a password (if supported)

**Requirements:** An open session is required.

**Example:**
```
viper sample.exe > export -z /tmp/sample.zip
viper sample.exe > export -7 -p /tmp/sample.7z
```

Sources: [docs/source/usage/commands.rst:184-201]()

### find

**Description:** Search for files in the local repository using various criteria.

**Usage:** `find [options] [key] [value]`

**Arguments:**
- `key` - Search criteria: `all`, `latest`, `name`, `type`, `mime`, `md5`, `sha1`, `sha256`, `tag`, `note`, `any`, `ssdeep`
- `value` - Search value (required for most keys)
- `-t, --tags` - List available tags and quit

**Search Keys:**
- **all** - Return all available files
- **latest** [limit] - Return the latest N files (default: 5)
- **name** pattern - Find files matching name pattern (wildcards supported)
- **md5/sha1/sha256** hash - Search by hash value
- **tag** name - Search by tag name (supports AND/OR operations)
- **note** pattern - Find files with notes matching pattern
- **any** pattern - Find files matching any field
- **ssdeep** hash - Find files by fuzzy hash

**Tag Search Operations:**
- OR: `find tag rat|trojan` - Files with either tag
- AND: `find tag rat&trojan` - Files with both tags

**Example:**
```
viper > find tag rat
+---+---------------+-----------------------+----------------------------------+
| # | Name          | Mime                  | MD5                              |
+---+---------------+-----------------------+----------------------------------+
| 1 | poisonivy.exe | application/x-dosexec | 22f77c113cc6d43d8c12ed3c9fb39825 |
+---+---------------+-----------------------+----------------------------------+

viper > find name *.pdf
viper > find latest 10
```

Sources: [docs/source/usage/commands.rst:204-245](), [viper/core/database.py:531-607]()

### help

**Description:** Show the help message with available commands.

**Usage:** `help`

**Arguments:** None

**Example:**
```
viper > help
Commands:
+----------------+-------------------------------------------------------------+
| Command        | Description                                                 |
+----------------+-------------------------------------------------------------+
| about          | Show information about this Viper instance                  |
| analysis       | View the stored analysis                                    |
...
```

Sources: [docs/source/usage/commands.rst:247-251]()

### info

**Description:** Display detailed information about the currently opened file including hashes, file type, and associated metadata.

**Usage:** `info`

**Arguments:** None

**Requirements:** An open session is required.

**Example:**
```
viper sample.exe > info
+--------+------------------------------------------------------------------+
| Key    | Value                                                            |
+--------+------------------------------------------------------------------+
| Name   | sample.exe                                                       |
| Tags   | rat, trojan                                                      |
| Path   | ~/.viper/binaries/5/0/8/5/50855f9321de846f...                   |
| Size   | 133007                                                           |
| Type   | PE32 executable (GUI) Intel 80386, for MS Windows               |
| Mime   | application/x-dosexec                                            |
| MD5    | 22f77c113cc6d43d8c12ed3c9fb39825                                 |
| SHA1   | dd639a7f682e985406256468d6df8a717e77b7f3                         |
| SHA256 | 50855f9321de846f6a02b264e25e4c59983badb912c3c51d8c71fcd517205f26 |
| SHA512 | 6743b06e8b243d513457949ad407d80992254c99b9835eb1ed03fbc0e88a062f0bb |
| SSdeep | 3072:I4lRkAehGfzmuqTPryFm8le+ZNX2TpF3Vb:I4lRkAehaKuqT+FDl7NXs7B      |
| CRC32  | 4090D32C                                                         |
| Parent | parent_file.zip - abc123...                                      |
| Children | child1.exe, child2.dll                                        |
+--------+------------------------------------------------------------------+
```

Sources: [docs/source/usage/commands.rst:252-276]()

### new

**Description:** Create a new file within Viper using the default text editor, then open a session with it.

**Usage:** `new`

**Arguments:** None

**Interactive:** Prompts for a title and opens the default editor (`$EDITOR` or nano).

**Example:**
```
viper > new
Enter a title for the new file: analysis_notes.txt
[*] Session opened on /tmp/tmpjo86tcr1
[*] New file with title "analysis_notes.txt" added to the current session
```

Sources: [docs/source/usage/commands.rst:278-288]()

### notes

**Description:** Manage notes associated with files or projects, supporting creation, viewing, editing, and deletion.

**Usage:** `notes [options]`

**Arguments:**
- `-l, --list` - List all notes for current context
- `-a, --add` - Add a new note
- `-v NOTE_ID, --view NOTE_ID` - View the specified note
- `-e NOTE_ID, --edit NOTE_ID` - Edit an existing note
- `-d NOTE_ID, --delete NOTE_ID` - Delete an existing note
- `-p, --project` - Use project notes instead of file-specific notes

**Context Behavior:**
- With file open + no `-p` flag: File-specific notes
- With file open + `-p` flag: Project notes
- No file open: Project notes only

**Example:**
```
viper sample.exe > notes --add
Enter a title for the new note: Behavioral Analysis
[Opens editor for note body]
[*] New note with title "Behavioral Analysis" added to the current file

viper sample.exe > notes --list
+----+--------------------+
| ID | Title              |
+----+--------------------+
| 1  | Behavioral Analysis|
| 2  | IOCs Found         |
+----+--------------------+

viper sample.exe > notes --view 1
[*] Title: Behavioral Analysis
[*] Body:
Sample shows network connections to suspicious domains...
```

Sources: [viper/core/ui/cmd/notes.py:14-119](), [docs/source/usage/commands.rst:290-344]()

### open

**Description:** Create a session by opening a file from various sources including the repository, filesystem, or URLs.

**Usage:** `open [options] <target|md5|sha256>`

**Arguments:**
- `target` - File path, hash, or URL (required)
- `-f, --file` - Treat target as a filesystem path
- `-u, --url` - Treat target as a URL to download
- `-l, --last` - Open file from last find results
- `-t, --tor` - Download URL through Tor proxy

**Source Types:**
1. **Hash lookup:** `open 22f77c113cc6d43d8c12ed3c9fb39825`
2. **File path:** `open -f /tmp/sample.exe`
3. **URL:** `open -u http://malicious.tld/sample.exe`
4. **Last results:** `open --last 1`

**Example:**
```
viper > open 22f77c113cc6d43d8c12ed3c9fb39825
[*] Session opened on ~/.viper/binaries/5/0/8/5/50855f9321de846f...
viper sample.exe >

viper > find all
+---+---------------+-----------------------+----------------------------------+
| # | Name          | Mime                  | MD5                              |
+---+---------------+-----------------------+----------------------------------+
| 1 | sample.exe    | application/x-dosexec | 22f77c113cc6d43d8c12ed3c9fb39825 |
+---+---------------+-----------------------+----------------------------------+
viper > open --last 1
[*] Session opened on ~/.viper/binaries/5/0/8/5/50855f9321de846f...
viper sample.exe >
```

Sources: [docs/source/usage/commands.rst:345-398]()

### parent

**Description:** Manage parent-child relationships between files in the repository.

**Usage:** `parent [options]`

**Arguments:**
- `-a SHA256, --add SHA256` - Add parent file by SHA256 hash
- `-d, --delete` - Remove parent relationship
- `-o, --open` - Open a session with the parent file

**Requirements:** An open session is required.

**Example:**
```
viper child.exe > parent -a 749bb1bccfae3bc1996ad093312c4dc1c475a3488a2ea9f269482ce9d90b9af8
[*] parent added to the currently opened file
[*] Refreshing session to update attributes...

viper child.exe > info
...
| Parent   | parent.zip - 749bb1bccfae3bc1996ad093312c4dc1c475a3488a2ea9f269482ce9d90b9af8 |
...

viper child.exe > parent -o
[*] Session opened on ~/.viper/binaries/7/4/9/b/749bb1bccfae3bc1996ad093312c4dc1c475a3488a2ea9f269482ce9d90b9af8
viper parent.zip >
```

Sources: [docs/source/usage/commands.rst:400-466]()

### projects

**Description:** List existing projects and switch between project workspaces.

**Usage:** `projects [options]`

**Arguments:**
- `-l, --list` - List all existing projects
- `-s PROJECT, --switch PROJECT` - Switch to the specified project

**Project Isolation:** Each project maintains separate:
- File repository (`binaries/` directory)
- SQLite database (`viper.db`)
- Command history (`.viperhistory`)

**Example:**
```
viper > projects -l
[*] Projects Available:
+--------------+--------------------------+---------+
| Project Name | Creation Time            | Current |
+--------------+--------------------------+---------+
| default      | Fri Jul 11 02:05:55 2014 | Yes     |
| malware_2024 | Sat Jan 15 10:30:22 2024 |         |
+--------------+--------------------------+---------+

viper > projects --switch malware_2024
[*] Switched to project malware_2024
malware_2024 viper >
```

**Auto-creation:** Switching to a non-existent project automatically creates it.

Sources: [docs/source/usage/commands.rst:468-516](), [viper/core/project.py:46-64]()

### rename

**Description:** Rename the file in the database (display name only, not the physical file).

**Usage:** `rename`

**Arguments:** None (prompts for new name)

**Requirements:** An open session is required.

**Example:**
```
viper sample.exe > rename
[*] Current name is: sample.exe
New name: malicious_trojan.exe
[*] Refreshing session to update attributes...
viper malicious_trojan.exe >
```

**Note:** This only changes the display name in the database, not the actual file on disk.

Sources: [docs/source/usage/commands.rst:518-547]()

### sessions

**Description:** List active sessions and switch between them.

**Usage:** `sessions [options]`

**Arguments:**
- `-l, --list` - List all existing sessions
- `-s SESSION_ID, --switch SESSION_ID` - Switch to the specified session

**Session Persistence:** Sessions remain available throughout the Viper execution until the program exits or project is changed.

**Example:**
```
viper sample1.exe > sessions --list
[*] Opened Sessions:
+---+---------------+----------------------------------+---------------------+---------+
| # | Name          | MD5                              | Created At          | Current |
+---+---------------+----------------------------------+---------------------+---------+
| 1 | sample1.exe   | 22f77c113cc6d43d8c12ed3c9fb39825 | 2014-07-12 01:36:14 | Yes     |
| 2 | sample2.exe   | 9b2de8b062a5538d2a126ba93835d1e9 | 2014-07-12 01:36:19 |         |
| 3 | sample3.exe   | 9f2520a3056543d49bb0f822d85ce5dd | 2014-07-12 01:36:23 |         |
+---+---------------+----------------------------------+---------------------+---------+

viper sample1.exe > sessions --switch 2
[*] Switched to session #2 on ~/.viper/binaries/6/7/6/a/676a818365c573e236245e8182db87ba1bc021c5d8ee7443b9f673f26e7fd7d1
viper sample2.exe >
```

Sources: [docs/source/usage/commands.rst:549-576]()

### stats

**Description:** Display statistical information about the current repository and all projects.

**Usage:** `stats`

**Arguments:** None

**Example:**
```
viper > stats
[*] Projects
+------+-------+
| Name | Count |
+------+-------+
| Main | 6     |
| Test | 10    |
+------+-------+
[*] Current Project
+----------+-------+
| Metric   | Count |
+----------+-------+
| Files    | 6     |
| Tags     | 15    |
| Notes    | 8     |
| Analysis | 23    |
+----------+-------+
```

Sources: [docs/source/usage/commands.rst:578-597]()

### store

**Description:** Store the currently opened file to the local repository with optional metadata.

**Usage:** `store [options]`

**Arguments:**
- `-d, --delete` - Delete the original file after storing
- `-f, --folder FOLDER` - Store all files from the specified folder
- `-e, --exclude PATTERN` - Exclude files matching pattern (with `-f`)
- `-i, --include PATTERN` - Include only files matching pattern (with `-f`)
- `-t, --tags TAGS` - Add tags to the stored file(s)
- `-n, --name NAME` - Specify a custom name for the file

**Storage Behavior:**
- Files are stored using SHA256-based directory structure
- Duplicate files (same SHA256) are automatically detected
- Original files can be preserved or deleted after storage

**Example:**
```
viper /tmp/sample.exe > store -t malware,trojan -n "Suspicious Sample"
[+] Stored file /tmp/sample.exe to ~/.viper/binaries/...

viper > store -f /tmp/malware_samples -t batch_analysis
[+] Stored 15 files from /tmp/malware_samples

viper > store -f /tmp/mixed -i "*.exe" -t executable
[+] Stored 3 executable files from /tmp/mixed
```

Sources: [viper/core/storage.py](), [viper/core/database.py:381-421]()

### tags

**Description:** Manage tags associated with the currently opened file.

**Usage:** `tags [options]`

**Arguments:**
- `-l, --list` - List all tags for the current file
- `-a TAGS, --add TAGS` - Add tags to the current file
- `-d TAG, --delete TAG` - Delete a tag from the current file

**Tag Format:** Tags can be provided as:
- Space-separated: `rat trojan windows`
- Comma-separated: `rat,trojan,windows`
- Single tag: `malware`

**Requirements:** An open session is required.

**Example:**
```
viper sample.exe > tags -a "rat trojan windows"
[+] Tags added to the current file

viper sample.exe > tags -l
[*] Tags for the current file:
- rat
- trojan  
- windows

viper sample.exe > tags -d trojan
[+] Tag 'trojan' removed from the current file
```

**Tag Cleanup:** When a tag is removed from all files, it's automatically deleted from the database.

Sources: [viper/core/database.py:227-296]()

### update-modules

**Description:** Download and install community modules from the official Viper modules repository.

**Usage:** `update-modules`

**Arguments:** None

**Installation Path:** Modules are installed to `~/.viper/modules/`

**Example:**
```
viper > update-modules
[*] Downloading modules from GitHub repository...
[+] Successfully updated module collection
[*] Restart Viper to load new modules
```

**Note:** Viper must be restarted to load newly downloaded modules.

Sources: [docs/source/usage/commands.rst:33](), [docs/source/installation/index.rst:56-60]()

## Command Error Handling

Commands implement consistent error handling patterns:

### Session Requirements
Many commands require an active session and will display:
```
[!] No open session. This command expects a file to be open.
```

### Database Requirements  
Commands that interact with stored files check database presence:
```
[!] The opened file doesn't appear to be in the database, have you stored it yet?
```

### Argument Validation
Invalid arguments trigger automatic help display via `ArgumentParser`.

Sources: [viper/core/ui/cmd/analysis.py:36-38](), [viper/core/ui/cmd/notes.py:42-44]()

## Output Redirection

All commands support output redirection using the `>` operator:

```
viper sample.exe > find all > /tmp/all_files.txt
Writing output to /tmp/all_files.txt

viper sample.exe > info > analysis_report.txt; tags -l >> analysis_report.txt
```

The redirection is handled at the console level before command execution.

Sources: [viper/core/ui/console.py:274-282]()

---

# Page: Module Reference

# Module Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/modules/test_lief.py](tests/modules/test_lief.py)
- [tests/modules/test_office.py](tests/modules/test_office.py)

</details>



This document provides technical reference documentation for all built-in analysis modules in the Viper framework. It covers module interfaces, command-line options, and capabilities for each module type.

For user-focused guides on using specific modules, see [Binary Analysis Modules](#5.1) and [Document Analysis](#5.2). For information on developing custom modules, see [Creating Modules](#6.2).

## Module Architecture Overview

Viper's analysis modules follow a plugin architecture where each module inherits from the `Module` abstract base class and implements standardized interfaces for command-line argument parsing and execution.

```mermaid
graph TB
    subgraph "Module Loading System"
        PLUGIN_LOADER["Plugin Loader"]
        MOD_SCAN["modules/ Directory Scanner"]
        MODULE_REGISTRY["__modules__ Registry"]
    end
    
    subgraph "Module Base Classes"
        MODULE_ABC["Module Abstract Base Class"]
        ARG_PARSER["ArgumentParser Interface"]
        CMD_LINE["set_commandline() Method"]
        RUN_METHOD["run() Method"]
    end
    
    subgraph "Binary Analysis Modules"
        LIEF_MOD["lief Module<br/>Multi-format Binary Analysis"]
        PE_MOD["pe Module<br/>PE32 Analysis"]
        ELF_MOD["elf Module<br/>ELF Analysis"]
    end
    
    subgraph "Document Analysis Modules"
        OFFICE_MOD["office Module<br/>Office Document Analysis"]
        EMAIL_MOD["email Module<br/>Email Analysis"]
        PDF_MOD["pdf Module<br/>PDF Analysis"]
    end
    
    subgraph "Android Analysis Modules"
        APK_MOD["apk Module<br/>Android Package Analysis"]
        DEX_MOD["dex Module<br/>DEX Analysis"]
    end
    
    subgraph "Pattern Matching Modules"
        YARA_MOD["yarascan Module<br/>YARA Rule Scanning"]
        FUZZY_MOD["fuzzy Module<br/>Fuzzy Hashing"]
    end
    
    PLUGIN_LOADER --> MOD_SCAN
    MOD_SCAN --> MODULE_REGISTRY
    
    MODULE_REGISTRY --> LIEF_MOD
    MODULE_REGISTRY --> OFFICE_MOD
    MODULE_REGISTRY --> APK_MOD
    MODULE_REGISTRY --> YARA_MOD
    
    MODULE_ABC --> ARG_PARSER
    MODULE_ABC --> CMD_LINE
    MODULE_ABC --> RUN_METHOD
    
    LIEF_MOD --> MODULE_ABC
    OFFICE_MOD --> MODULE_ABC
    APK_MOD --> MODULE_ABC
    YARA_MOD --> MODULE_ABC
```

**Sources:** [tests/modules/test_lief.py:11-18](), [tests/modules/test_office.py:11-17]()

## Module Interface Specification

All analysis modules implement the following standardized interface:

```mermaid
classDiagram
    class Module {
        <<abstract>>
        +parser: ArgumentParser
        +set_commandline(args: list)
        +run()
        +cmd_name: str
        +description: str
    }
    
    class ArgumentErrorCallback {
        <<exception>>
        +message: str
    }
    
    class LiefModule {
        +parser: ArgumentParser
        +set_commandline(args: list)
        +run()
        +cmd_name: "lief"
        +description: "extract information from ELF, PE, MachO, DEX, OAT, ART and VDEX"
    }
    
    class OfficeModule {
        +parser: ArgumentParser
        +set_commandline(args: list)  
        +run()
        +cmd_name: "office"
        +description: "Office Document Parser"
    }
    
    Module <|-- LiefModule
    Module <|-- OfficeModule
    Module ..> ArgumentErrorCallback : raises
```

**Sources:** [tests/modules/test_lief.py:26-43](), [tests/modules/test_office.py:21-30]()

## Binary Analysis Modules

### LIEF Module

The `lief` module provides comprehensive binary analysis capabilities for multiple file formats using the LIEF library.

| Binary Format | Subcommand | Key Options |
|---------------|------------|-------------|
| ELF | `elf` | `--sections`, `--segments`, `--header`, `--symbols`, `--dynamic` |
| PE | `pe` | `--sections`, `--imports`, `--exports`, `--resources`, `--signature` |
| MachO | `macho` | `--sections`, `--segments`, `--header`, `--symbols`, `--uuid` |
| DEX | `dex` | `--header`, `--map`, `--classes`, `--strings` |
| OAT | `oat` | `--header`, `--classes`, `--methods`, `--dexfiles` |
| ART | `art` | `--header`, `--androidversion` |
| VDEX | `vdex` | `--header`, `--androidversion` |

#### ELF Analysis Options

```mermaid
graph TD
    ELF_CMD["lief elf"]
    
    ELF_CMD --> SECTIONS["--sections<br/>Display ELF sections"]
    ELF_CMD --> SEGMENTS["--segments<br/>Display ELF segments"]  
    ELF_CMD --> HEADER["--header<br/>Display ELF header"]
    ELF_CMD --> SYMBOLS["--symbols<br/>Display static/dynamic symbols"]
    ELF_CMD --> DYNAMIC["--dynamic<br/>Display dynamic libraries"]
    ELF_CMD --> ENTROPY["--entropy<br/>Calculate entropy"]
    ELF_CMD --> RELOCATIONS["--relocations<br/>Display relocations"]
    ELF_CMD --> NOTES["--notes<br/>Display notes"]
    ELF_CMD --> WRITE["--write<br/>Write modified binary"]
    
    SYMBOLS --> STATIC_SYM["--staticsymbols<br/>Static symbols only"]
    SYMBOLS --> DYN_SYM["--dynamicsymbols<br/>Dynamic symbols only"]
    SYMBOLS --> EXP_SYM["--expsymbols<br/>Exported symbols"]
    SYMBOLS --> IMP_SYM["--impsymbols<br/>Imported symbols"]
```

#### PE Analysis Options

```mermaid
graph TD
    PE_CMD["lief pe"]
    
    PE_CMD --> PE_SECTIONS["--sections<br/>Display PE sections"]
    PE_CMD --> PE_HEADER["--header<br/>Display PE header"]
    PE_CMD --> PE_IMPORTS["--imports<br/>Display imports"]
    PE_CMD --> PE_DLLS["--dlls<br/>Display DLLs"]
    PE_CMD --> PE_RESOURCES["--resources<br/>Display resources"]
    PE_CMD --> PE_SIGNATURE["--signature<br/>Display signature"]
    PE_CMD --> PE_ICONS["--icons<br/>Display icons"]
    PE_CMD --> PE_MANIFEST["--manifest<br/>Display manifest"]
    
    PE_IMPORTS --> IMPHASH["--imphash<br/>Calculate import hash"]
    PE_RESOURCES --> EXTRACT_ICONS["--extracticons<br/>Extract icon files"]
    PE_RESOURCES --> RESOURCE_TYPES["--resourcestypes<br/>Available resource types"]
    PE_RESOURCES --> LANGS["--langs<br/>Available languages"]
    PE_SIGNATURE --> DEBUG["--debug<br/>Debug information"]
```

**Sources:** [tests/modules/test_lief.py:69-321](), [tests/modules/test_lief.py:397-977]()

### Android Binary Analysis

The `lief` module provides specialized support for Android binary formats:

| Format | Purpose | Key Analysis Options |
|--------|---------|---------------------|
| DEX | Dalvik Executable | Classes, methods, strings, header |
| OAT | Optimized Android Runtime | Classes, methods, DEX extraction |
| ART | Android Runtime | Header, Android version |
| VDEX | Verified DEX | Header, Android version |

#### OAT Analysis Workflow

```mermaid
graph LR
    OAT_FILE["OAT File"]
    
    OAT_FILE --> HEADER_ANALYSIS["--header<br/>OAT Header Analysis"]
    OAT_FILE --> CLASS_ANALYSIS["--classes<br/>List Classes"]
    OAT_FILE --> DEX_EXTRACTION["--extractdexfiles<br/>Extract DEX Files"]
    
    CLASS_ANALYSIS --> METHOD_ANALYSIS["--methods<br/>--classname CLASS<br/>Analyze Methods"]
    DEX_EXTRACTION --> DEX_FILES["Extracted .dex Files"]
    
    METHOD_ANALYSIS --> METHOD_DETAILS["Method Information<br/>Bytecode Analysis"]
    HEADER_ANALYSIS --> ANDROID_VER["--androidversion<br/>Android Version Info"]
```

**Sources:** [tests/modules/test_lief.py:553-1321]()

## Document Analysis Modules

### Office Module

The `office` module provides comprehensive analysis of Microsoft Office documents using oletools and other libraries.

| Option | Purpose | Output |
|--------|---------|--------|
| `-m, --meta` | Extract metadata | Creation time, last saved, comments |
| `-o, --oleid` | OLE identification | Macro detection, suspicious indicators |
| `-s, --streams` | List OLE streams | Stream names, timestamps, sizes |
| `-v, --vba` | Extract VBA macros | Macro code, suspicious patterns |
| `-e, --export` | Export embedded objects | Extracted files to directory |
| `-c, --code` | Export VBA source | VBA code files |

#### Office Document Analysis Flow

```mermaid
graph TD
    OFFICE_DOC["Office Document"]
    
    OFFICE_DOC --> META_ANALYSIS["office -m<br/>Metadata Analysis"]
    OFFICE_DOC --> OLE_ANALYSIS["office -o<br/>OLE ID Analysis"]
    OFFICE_DOC --> STREAM_ANALYSIS["office -s<br/>Stream Analysis"]
    OFFICE_DOC --> VBA_ANALYSIS["office -v<br/>VBA Analysis"]
    
    META_ANALYSIS --> META_OUTPUT["Creation Time<br/>Last Saved Time<br/>Comments<br/>Author Info"]
    OLE_ANALYSIS --> OLE_OUTPUT["Macro Detection<br/>Suspicious Indicators<br/>Document Type"]
    STREAM_ANALYSIS --> STREAM_OUTPUT["Stream Names<br/>Timestamps<br/>Sizes"]
    VBA_ANALYSIS --> VBA_OUTPUT["Macro Code<br/>Suspicious Patterns<br/>IOCs"]
    
    OFFICE_DOC --> EXPORT_ANALYSIS["office -e<br/>Export Objects"]
    OFFICE_DOC --> CODE_ANALYSIS["office -c<br/>Export VBA Code"]
    
    EXPORT_ANALYSIS --> EXPORTED_FILES["Embedded Objects<br/>Extracted Files"]
    CODE_ANALYSIS --> VBA_FILES[".bas Files<br/>VBA Source Code"]
```

**Sources:** [tests/modules/test_office.py:56-128]()

## Pattern Matching Modules

### YARA Module

The `yarascan` module integrates YARA pattern matching capabilities for signature-based detection.

### Fuzzy Hashing Module

The `fuzzy` module provides fuzzy hashing capabilities using ssdeep for similarity detection.

## Module Registration and Discovery

Modules are automatically discovered and registered through the plugin system:

```mermaid
graph TB
    STARTUP["Viper Startup"]
    
    STARTUP --> SCAN_MODULES["Scan modules/ Directory"]
    SCAN_MODULES --> LOAD_MODULES["Load Module Classes"]
    LOAD_MODULES --> VALIDATE_INTERFACE["Validate Module Interface"]
    VALIDATE_INTERFACE --> REGISTER_MODULE["Register in __modules__"]
    
    REGISTER_MODULE --> MODULE_ENTRY["__modules__[name] = {<br/>'obj': ModuleClass,<br/>'description': description<br/>}"]
    
    subgraph "Module Requirements"
        INHERIT_MODULE["Inherit from Module"]
        IMPLEMENT_RUN["Implement run() method"]
        DEFINE_PARSER["Define ArgumentParser"]
        SET_DESCRIPTION["Set description attribute"]
    end
    
    VALIDATE_INTERFACE --> INHERIT_MODULE
    VALIDATE_INTERFACE --> IMPLEMENT_RUN
    VALIDATE_INTERFACE --> DEFINE_PARSER
    VALIDATE_INTERFACE --> SET_DESCRIPTION
```

**Sources:** [tests/modules/test_lief.py:18](), [tests/modules/test_office.py:17]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/final_remarks/index.rst](docs/source/final_remarks/index.rst)

</details>



This page describes Viper's documentation build system, including its architecture, build process, and how to contribute to the documentation. The system uses Sphinx to generate multiple output formats from reStructuredText source files.

For information about configuring the Viper application itself, see [Configuration Reference](#7.1). For details about specific commands and modules, see [Command Reference](#7.2) and [Module Reference](#7.3).

## Documentation Architecture

Viper's documentation system is built on Sphinx, a Python documentation generator that supports multiple output formats and provides extensive cross-referencing capabilities. The system follows standard Sphinx conventions and practices.

```mermaid
graph TB
    subgraph "Source Files"
        RST_FILES["reStructuredText Files<br/>*.rst"]
        CONF_PY["conf.py<br/>Sphinx Configuration"]
        STATIC_FILES["_static/<br/>Static Assets"]
        TEMPLATES["_templates/<br/>Custom Templates"]
    end
    
    subgraph "Build System"
        SPHINX_BUILD["sphinx-build<br/>Core Build Engine"]
        MAKEFILE["Makefile<br/>Build Orchestration"]
        MAKE_BAT["make.bat<br/>Windows Build Script"]
    end
    
    subgraph "Output Formats"
        HTML_OUT["HTML Documentation<br/>build/html/"]
        PDF_OUT["PDF Documentation<br/>build/latex/"]
        MAN_OUT["Manual Pages<br/>build/man/"]
        EPUB_OUT["EPUB Format<br/>build/epub/"]
        TEXT_OUT["Plain Text<br/>build/text/"]
    end
    
    RST_FILES --> SPHINX_BUILD
    CONF_PY --> SPHINX_BUILD
    STATIC_FILES --> SPHINX_BUILD
    TEMPLATES --> SPHINX_BUILD
    
    MAKEFILE --> SPHINX_BUILD
    MAKE_BAT --> SPHINX_BUILD
    
    SPHINX_BUILD --> HTML_OUT
    SPHINX_BUILD --> PDF_OUT
    SPHINX_BUILD --> MAN_OUT
    SPHINX_BUILD --> EPUB_OUT
    SPHINX_BUILD --> TEXT_OUT
```

**Documentation Build Architecture**

The documentation system transforms reStructuredText source files into multiple output formats through Sphinx's build engine, coordinated by platform-specific build scripts.

Sources: [docs/source/conf.py:1-243](), [docs/Makefile:1-154](), [docs/make.bat:1-191]()

## Build System Configuration

The documentation build system is configured through the Sphinx configuration file, which defines project metadata, build options, and output format specifications.

### Core Configuration

| Setting | Value | Purpose |
|---------|--------|---------|
| `project` | "Viper" | Project name displayed in documentation |
| `copyright` | "2014-2019, Claudio Guarnieri" | Copyright notice |
| `version` | "2.0" | Short version number |
| `release` | "2.0-dev" | Full version including development tags |
| `source_suffix` | ".rst" | Source file extension |
| `master_doc` | "index" | Root document name |

Sources: [docs/source/conf.py:42-53]()

### Output Format Configuration

The system supports multiple output formats, each with specific configuration:

```mermaid
graph LR
    subgraph "Input Configuration"
        CONF_PY["conf.py<br/>Build Settings"]
        RST_SOURCE["RST Source Files<br/>docs/source/"]
    end
    
    subgraph "Build Targets"
        HTML_TARGET["html<br/>Standalone HTML"]
        PDF_TARGET["latexpdf<br/>PDF via LaTeX"]
        MAN_TARGET["man<br/>Unix Manual Pages"]
        EPUB_TARGET["epub<br/>eBook Format"]
        TEXT_TARGET["text<br/>Plain Text"]
        JSON_TARGET["json<br/>JSON Output"]
    end
    
    subgraph "Output Locations"
        HTML_BUILD["build/html/"]
        LATEX_BUILD["build/latex/"]
        MAN_BUILD["build/man/"]
        EPUB_BUILD["build/epub/"]
        TEXT_BUILD["build/text/"]
        JSON_BUILD["build/json/"]
    end
    
    CONF_PY --> HTML_TARGET
    CONF_PY --> PDF_TARGET
    CONF_PY --> MAN_TARGET
    CONF_PY --> EPUB_TARGET
    CONF_PY --> TEXT_TARGET
    CONF_PY --> JSON_TARGET
    
    RST_SOURCE --> HTML_TARGET
    RST_SOURCE --> PDF_TARGET
    RST_SOURCE --> MAN_TARGET
    RST_SOURCE --> EPUB_TARGET
    RST_SOURCE --> TEXT_TARGET
    RST_SOURCE --> JSON_TARGET
    
    HTML_TARGET --> HTML_BUILD
    PDF_TARGET --> LATEX_BUILD
    MAN_TARGET --> MAN_BUILD
    EPUB_TARGET --> EPUB_BUILD
    TEXT_TARGET --> TEXT_BUILD
    JSON_TARGET --> JSON_BUILD
```

**Build Target and Output Configuration**

Each build target produces output in a specific format and location within the build directory structure.

Sources: [docs/source/conf.py:90-243](), [docs/Makefile:17-154]()

## Directory Structure

The documentation follows Sphinx's standard directory layout with source files separated from build outputs:

```
docs/
├── Makefile              # Unix build orchestration
├── make.bat             # Windows build script
├── source/              # Documentation source files
│   ├── conf.py         # Sphinx configuration
│   ├── index.rst       # Master document
│   ├── _static/        # Static assets (CSS, images)
│   ├── _templates/     # Custom Sphinx templates
│   └── final_remarks/  # Content sections
│       └── index.rst
└── build/              # Generated documentation
    ├── html/           # HTML output
    ├── latex/          # LaTeX/PDF output
    ├── man/            # Manual pages
    ├── epub/           # EPUB format
    └── text/           # Plain text
```

Sources: [docs/source/conf.py:31-40](), [docs/source/final_remarks/index.rst:1-109]()

## Build Process

The documentation build process uses standard Sphinx workflows with platform-specific orchestration scripts.

### Unix/Linux Build Process

The `Makefile` provides targets for different output formats:

| Target | Command | Output Location |
|--------|---------|----------------|
| `html` | `make html` | `build/html/` |
| `latexpdf` | `make latexpdf` | `build/latex/` |
| `man` | `make man` | `build/man/` |
| `epub` | `make epub` | `build/epub/` |
| `text` | `make text` | `build/text/` |
| `clean` | `make clean` | Removes `build/` directory |

### Windows Build Process

The `make.bat` script provides equivalent functionality on Windows systems with the same target names and output locations.

### Build Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `SPHINXBUILD` | `sphinx-build` | Sphinx executable path |
| `BUILDDIR` | `build` | Output directory |
| `SPHINXOPTS` | (empty) | Additional Sphinx options |
| `PAPER` | (empty) | Paper size for LaTeX output |

Sources: [docs/Makefile:4-16](), [docs/make.bat:5-14]()

## Content Organization

The documentation uses reStructuredText format with specific organizational patterns for different content types.

### Developer Information

The documentation includes contributor acknowledgments and development participation guidelines:

```mermaid
graph TB
    subgraph "Contributor Documentation"
        DEV_LIST["Developer Credits<br/>Git shortlog output"]
        CONTRIB_GUIDE["Contribution Guidelines<br/>GitHub CONTRIBUTING.md"]
        COMM_CHANNELS["Communication Channels<br/>IRC, GitHub Issues"]
    end
    
    subgraph "External References"
        GITHUB_ISSUES["GitHub Issues<br/>github.com/viper-framework/viper/issues"]
        CONTRIB_MD["CONTRIBUTING.md<br/>github.com/viper-framework/viper"]
        FREENODE_IRC["IRC Channel<br/>#viper on FreeNode"]
    end
    
    DEV_LIST --> CONTRIB_GUIDE
    CONTRIB_GUIDE --> GITHUB_ISSUES
    CONTRIB_GUIDE --> CONTRIB_MD
    COMM_CHANNELS --> FREENODE_IRC
```

**Developer Contribution Documentation Structure**

The documentation provides structured pathways for new contributors to engage with the project.

Sources: [docs/source/final_remarks/index.rst:4-108]()

## Contributing to Documentation

To contribute to Viper's documentation:

### Prerequisites

- Python with Sphinx installed
- Basic familiarity with reStructuredText syntax
- Access to the Viper source repository

### Workflow

1. **Setup**: Clone the repository and navigate to the `docs/` directory
2. **Edit**: Modify or create `.rst` files in `docs/source/`
3. **Build**: Run `make html` to generate HTML output
4. **Review**: Check output in `build/html/` directory
5. **Test**: Verify all build targets work: `make clean && make html`
6. **Submit**: Create pull request with documentation changes

### Common Build Targets

| Purpose | Command | Use Case |
|---------|---------|----------|
| Development | `make html` | Quick preview during editing |
| Full validation | `make clean && make html` | Final verification |
| Cross-platform | `make text` | Ensure content renders correctly |
| Link checking | `make linkcheck` | Verify external links |

Sources: [docs/Makefile:19-154](), [docs/source/final_remarks/index.rst:96-108]()