<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · extra page Configuration UI · fetched 2026-11-16 -->

# Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/config/mod.rs](objdiff-core/src/config/mod.rs)
- [objdiff-gui/src/app.rs](objdiff-gui/src/app.rs)
- [objdiff-gui/src/app_config.rs](objdiff-gui/src/app_config.rs)
- [objdiff-gui/src/config.rs](objdiff-gui/src/config.rs)
- [objdiff-gui/src/views/config.rs](objdiff-gui/src/views/config.rs)

</details>



This page details the configuration interface components of the objdiff GUI application. The configuration UI allows users to customize settings for the diff tool, manage project properties, and configure architecture-specific options. For information about project configuration files, see [Project Configuration](#5.1).

## Overview

The Configuration UI in objdiff consists of several components that provide access to different types of settings:

1. **Side Panel** - Contains project selection, object filtering, and update checking
2. **Project Settings Window** - Configures project directories and build options
3. **Architecture Settings Window** - Adjusts architecture-specific diffing behaviors
4. **Configuration Menu Options** - Additional settings in dropdown menus

```mermaid
flowchart TD
    subgraph "Configuration UI Components"
        SidePanel["Side Panel"]
        ProjectWindow["Project Settings Window"]
        ArchWindow["Architecture Settings Window"]
        ConfigMenu["Configuration Menu Options"]
    end

    subgraph "Configuration Data Models"
        AppConfig["AppConfig"]
        ProjectConfig["ProjectConfig"]
        DiffObjConfig["DiffObjConfig"]
        ObjectConfig["ObjectConfig"]
    end

    SidePanel --> |"Updates/Displays"| AppConfig
    ProjectWindow --> |"Updates"| AppConfig
    ProjectWindow --> |"Reads/Writes"| ProjectConfig
    ArchWindow --> |"Updates"| DiffObjConfig
    ConfigMenu --> |"Updates"| AppConfig
    ConfigMenu --> |"Updates"| DiffObjConfig
    
    AppConfig --> |"Contains"| DiffObjConfig
    AppConfig --> |"References"| ObjectConfig
```

Sources: [objdiff-gui/src/app.rs:91-146](), [objdiff-gui/src/views/config.rs:161-339](), [objdiff-gui/src/views/config.rs:848-857]()

## Configuration Data Models

The configuration UI interacts with several core data structures that store user preferences and project settings.

### AppConfig

The `AppConfig` structure is the central repository for all application settings, containing:

- Project and object directory paths
- Build options (make command, build targets)
- Selected object information
- Watch patterns for file changes
- Architecture-specific diffing options

```mermaid
classDiagram
    class AppConfig {
        +version: u32
        +custom_make: Option~String~
        +custom_args: Option~Vec~String~~
        +selected_wsl_distro: Option~String~
        +project_dir: Option~PathBuf~
        +target_obj_dir: Option~PathBuf~
        +base_obj_dir: Option~PathBuf~
        +selected_obj: Option~ObjectConfig~
        +build_base: bool
        +build_target: bool
        +rebuild_on_changes: bool
        +auto_update_check: bool
        +watch_patterns: Vec~Glob~
        +recent_projects: Vec~String~
        +diff_obj_config: DiffObjConfig
    }

    class ObjectConfig {
        +name: String
        +target_path: Option~PathBuf~
        +base_path: Option~PathBuf~
        +reverse_fn_order: Option~bool~
        +complete: Option~bool~
        +hidden: bool
        +scratch: Option~ScratchConfig~
        +source_path: Option~PathBuf~
        +symbol_mappings: BTreeMap~String,String~
    }

    class DiffObjConfig {
        +function_reloc_diffs: FunctionRelocDiffs
        +space_between_args: bool
        +combine_data_sections: bool
        +x86_formatter: X86Formatter
        +mips_abi: MipsAbi
        +arm_arch_version: ArmArchVersion
        +arm_unified_syntax: bool
    }

    AppConfig --> "1" DiffObjConfig: contains
    AppConfig --> "0..1" ObjectConfig: references
```

Sources: [objdiff-gui/src/app.rs:191-246](), [objdiff-gui/src/app.rs:92-109]()

### ProjectConfig

The `ProjectConfig` structure represents the persisted project configuration file (objdiff.json/yaml) and contains:

- Build settings (custom make, args)
- Path configurations (target/base directories)
- Object unit definitions
- Watch patterns for file monitoring

When a project configuration file exists, it takes precedence over the application configuration for project-specific settings.

Sources: [objdiff-core/src/config/mod.rs:14-66]()

## Side Panel Configuration

The side panel provides quick access to updates and object selection:

### Updates Section

- Displays current and available version information
- Allows checking for updates manually
- Provides options for automatic or manual updating

### Object Selection

- Tree view of available objects in the project
- Filtering options based on name, status, or visibility
- Selection of which object to diff

```mermaid
flowchart TD
    subgraph "Side Panel Configuration"
        Updates["Updates Section"]
        Objects["Object Selection Tree"]
        Filters["Filter Controls"]
        
        Updates --> VersionCheck["Check For Updates"]
        Updates --> UpdateOptions["Update Methods"]
        
        Objects --> ObjectNodes["Object Tree Nodes"]
        Objects --> Selection["Object Selection"]
        
        Filters --> SearchFilter["Name Filter"]
        Filters --> StatusFilters["Status Filters"]
        Filters --> VisibilityFilter["Hidden Objects Toggle"]
    end
    
    VersionCheck --> JobQueue["JobQueue (CheckUpdate)"]
    UpdateOptions --> JobQueue
    Selection --> AppState["AppState.config.selected_obj"]
    ObjectNodes --> ProjectObjectNode["ProjectObjectNode Tree"]
```

The side panel configuration interface allows filtering objects based on multiple criteria:
- Text search filtering
- Visibility filters (show/hide objects marked as hidden)
- Status filters (diffable objects, incomplete objects)

It uses a tree-based view to organize objects by directory structure, with collapsible folders and object entries.

Sources: [objdiff-gui/src/views/config.rs:161-339](), [objdiff-gui/src/config.rs:8-12](), [objdiff-gui/src/app.rs:246-262]()

## Project Settings Window

The project settings window provides a dedicated interface for configuring core project properties:

### Project Directory Configuration

- Setting the root project directory
- Configuring target and base object directories
- Build options for both target and base objects

### Build Configuration

- Custom build command specification
- WSL integration options (on Windows)
- Build trigger options

### File Watching Configuration

- Toggle for automatic rebuilding on file changes
- File pattern configuration for what files to watch

```mermaid
flowchart TD
    subgraph "Project Settings Window"
        ProjectDir["Project Directory Config"]
        BuildConfig["Build Configuration"]
        WatchConfig["Watch Configuration"]
        
        ProjectDir --> RootDir["Root Project Directory"]
        ProjectDir --> TargetDir["Target Objects Directory"]
        ProjectDir --> BaseDir["Base Objects Directory"]
        
        BuildConfig --> BuildCommand["Custom Build Command"]
        BuildConfig --> WSLOptions["WSL Integration"]
        BuildConfig --> BuildToggles["Build Target/Base Options"]
        
        WatchConfig --> RebuildToggle["Rebuild on Changes"]
        WatchConfig --> Patterns["File Watch Patterns"]
    end
    
    RootDir --> LoadConfig["Load ProjectConfig"]
    TargetDir --> ObjConfig["Update ObjectConfig"]
    BaseDir --> ObjConfig
    BuildCommand --> ConfigUpdate["Update AppConfig"]
    WSLOptions --> ConfigUpdate
    BuildToggles --> ConfigUpdate
    RebuildToggle --> ConfigUpdate
    Patterns --> WatcherChange["Update File Watcher"]
```

The project settings window also provides contextual help for each option, explaining its purpose and impact on the diffing process.

Sources: [objdiff-gui/src/views/config.rs:544-846](), [objdiff-gui/src/views/config.rs:574-605](), [objdiff-gui/src/views/config.rs:779-845]()

## Architecture Settings Window

The architecture settings window allows configuration of CPU architecture-specific diffing behaviors:

### Architecture-Specific Options

Each supported architecture (MIPS, ARM, x86, etc.) has its own set of configurable options that control how assembly code is displayed and compared:

- **MIPS options**: ABI conventions, instruction categorization
- **ARM options**: Architecture version, register naming, syntax style
- **x86 options**: Instruction formatting styles
- **General options**: Relocation handling, formatting preferences

```mermaid
flowchart TD
    subgraph "Architecture Settings Window"
        ArchConfig["Architecture Config"]
        
        ArchConfig --> MIPSConfig["MIPS Settings"]
        ArchConfig --> ARMConfig["ARM Settings"]
        ArchConfig --> X86Config["x86 Settings"]
        ArchConfig --> GeneralConfig["General Settings"]
        
        MIPSConfig --> MIPSAbi["MIPS ABI"]
        MIPSConfig --> InstrCategory["Instruction Categories"]
        
        ARMConfig --> ARMVersion["Architecture Version"]
        ARMConfig --> ARMSyntax["Unified/Split Syntax"]
        ARMConfig --> RegisterNaming["Register Naming"]
        
        X86Config --> X86Formatter["Instruction Formatter"]
        
        GeneralConfig --> RelocDiffs["Relocation Differences"]
        GeneralConfig --> FormatOptions["Formatting Options"]
    end
    
    ArchConfig --> DiffObjConfig["Update DiffObjConfig"]
    DiffObjConfig --> QueueReload["Queue Reload"]
```

The architecture settings window organizes options into groups by architecture type, with each option providing contextual help explaining its purpose.

Sources: [objdiff-gui/src/views/config.rs:848-947](), [objdiff-gui/src/views/config.rs:927-947]()

## Configuration Workflow

The configuration UI integrates with several key workflows in the application:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI as "Configuration UI"
    participant AppState as "App State"
    participant FileSystem
    participant JobQueue
    
    User->>ConfigUI: Change setting
    ConfigUI->>AppState: Update configuration
    AppState->>AppState: Mark appropriate change flags
    
    alt Project settings changed
        AppState->>FileSystem: Load/Save project config
        AppState->>AppState: Update project objects
    else Build settings changed
        AppState->>AppState: Set queue_build flag
    else Watch settings changed
        AppState->>AppState: Set watcher_change flag
    else Arch settings changed
        AppState->>AppState: Set queue_reload flag
    end
    
    AppState->>JobQueue: Schedule necessary jobs
    JobQueue-->>User: UI updates with results
```

### Configuration Loading

When the application starts, it:
1. Loads saved application configuration from persistent storage
2. If a project directory is configured, attempts to load project configuration
3. Updates UI state to reflect the loaded configuration

### Configuration Changes

When a setting is changed:
1. The UI updates the appropriate state in the `AppState`
2. Change flags are set to trigger necessary actions
3. Actions like rebuilding, reloading objects, or updating the file watcher may be triggered

### Configuration Saving

Configuration is saved:
1. When the application closes (application settings)
2. When specific project settings are changed (project configuration file)

Sources: [objdiff-gui/src/app.rs:376-405](), [objdiff-gui/src/app.rs:798-806](), [objdiff-gui/src/config.rs:75-131]()

## Integration with Project Configuration Files

The configuration UI provides seamless integration with project configuration files:

### Loading Project Configuration

When a project directory is selected, the system:
1. Searches for configuration files (`objdiff.json`, `objdiff.yml`, etc.)
2. Parses the file if found and updates the application state
3. Disables UI controls for settings specified in the project file
4. Builds object trees based on the configuration

### Overriding UI Settings

When a project configuration file exists:
1. Certain UI controls are disabled to prevent conflicts
2. Disabled controls display a message explaining they're set by the config file
3. Settings from the file take precedence over application settings

### Saving Project Changes

When supported settings are changed through the UI:
1. The project configuration file is updated
2. File timestamps are checked to prevent overwriting external changes
3. Error handling provides feedback if saving fails

Sources: [objdiff-gui/src/views/config.rs:545-567](), [objdiff-gui/src/config.rs:75-131](), [objdiff-core/src/config/mod.rs:238-264]()

## Configuration UI State Management

The configuration UI maintains several state objects to track UI interaction:

### ConfigViewState

The `ConfigViewState` structure tracks:
- Update checking and results
- Running jobs
- Filter and search state
- File dialog state

### File Dialog Integration

The configuration UI includes file dialog integration for:
- Selecting project directories
- Choosing object directories
- Picking individual object files

```mermaid
classDiagram
    class ConfigViewState {
        +check_update: Option~CheckUpdateResult~
        +check_update_running: bool
        +queue_check_update: bool
        +update_running: bool
        +queue_update: Option~String~
        +build_running: bool
        +queue_build: bool
        +watch_pattern_text: String
        +object_search: String
        +filter_diffable: bool
        +filter_incomplete: bool
        +show_hidden: bool
        +file_dialog_state: FileDialogState
        +pre_update(jobs, state)
        +post_update(ctx, jobs, state)
    }

    class FileDialogState {
        +poll(): FileDialogResult
        +queue(dialog_fn, result_type)
    }

    class FileDialogResult {
        <<enumeration>>
        None
        ProjectDir
        TargetDir
        BaseDir
        Object
    }

    ConfigViewState --> "1" FileDialogState: contains
    FileDialogState --> FileDialogResult: produces
```

The UI state management handles asynchronous operations like file dialogs and update checking, ensuring the UI remains responsive during these operations.

Sources: [objdiff-gui/src/views/config.rs:34-51](), [objdiff-gui/src/views/config.rs:53-126]()

## Summary

The Configuration UI in objdiff provides a comprehensive interface for managing application, project, and architecture-specific settings. It seamlessly integrates with project configuration files while providing immediate feedback and contextual help for users.

Key features of the Configuration UI include:
- Project directory and build configuration
- Object selection and filtering
- Architecture-specific diffing options
- File watching for automatic rebuilds
- Update checking and management

This interface serves as the control center for configuring how objdiff operates, allowing users to customize the diffing experience to their specific needs and project requirements.

---

