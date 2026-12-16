<!-- source: DeepWiki mcp.deepwiki.com · repo viper-framework/viper · page 7 Reference · fetched 2026-11-16 -->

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

