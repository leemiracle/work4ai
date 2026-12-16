<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 8 Project Tools · fetched 2026-11-12 -->

# Project Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor-standalone/Cargo.toml
- editor/Cargo.toml
- editor/src/export/mod.rs
- editor/src/interaction/terrain.rs
- editor/src/light.rs
- editor/src/plugins/absm/parameter.rs
- editor/src/plugins/inspector/editors/script.rs
- editor/src/plugins/inspector/mod.rs
- editor/src/plugins/ragdoll.rs
- editor/src/plugins/settings.rs
- editor/src/scene/settings/mod.rs
- fyrox-animation/Cargo.toml
- fyrox-core-derive/Cargo.toml
- fyrox-core/Cargo.toml
- fyrox-dylib/Cargo.toml
- fyrox-graph/Cargo.toml
- fyrox-graphics/Cargo.toml
- fyrox-impl/Cargo.toml
- fyrox-math/Cargo.toml
- fyrox-resource/Cargo.toml
- fyrox-scripts/Cargo.toml
- fyrox-sound/Cargo.toml
- fyrox-ui/Cargo.toml
- fyrox-ui/src/utils.rs
- fyrox/Cargo.toml
- project-manager/src/main.rs
- project-manager/src/manager.rs
- project-manager/src/project.rs
- project-manager/src/settings.rs
- project-manager/src/upgrade.rs
- project-manager/src/utils.rs
- template/Cargo.toml
- template/LICENSE
- template/README.md
- template/src/main.rs

</details>



Project Tools in Fyrox Engine are a suite of utilities for creating, managing, and building game projects. These tools streamline the workflow for developers, from project generation to execution. This page covers the core project management utilities and how they interact.

For information about the Fyrox Editor which is used to edit scenes within a project, see [Editor](#2).

## Project Management System Overview

The Fyrox project management system consists of several interconnected tools:

```mermaid
graph TD
    subgraph "Project Tools"
        PM["Project Manager"] -- "uses" --> TG["Template Generator"]
        PM -- "uses" --> BT["Build Tools"]
        TG -- "provides templates" --> PS["Project Structure"]
        BT -- "builds" --> PS
    end
    
    subgraph "Runtime Components"
        Editor["Fyrox Editor"]
        Executor["Game Executor"]
        PS -- "edited by" --> Editor
        PS -- "executed by" --> Executor
    end
    
    User -- "interacts with" --> PM
    User -- "runs" --> Editor
    User -- "runs" --> Executor
```

*Overview of Project Tools*

Sources: [project-manager/src/manager.rs:1-250](), [template/src/main.rs:21-106](), [project-manager/src/manager.rs:69-69]()

## Project Manager

The Project Manager is a graphical application that provides a user interface for creating, importing, editing, running, and managing Fyrox game projects. It serves as the entry point for working with Fyrox projects.

```mermaid
classDiagram
    class ProjectManager {
        +root_grid: Handle<UiNode>
        +projects: Handle<UiNode>
        +settings: Settings
        +mode: Mode
        +create()
        +import()
        +edit()
        +run()
        +delete()
        +upgrade()
        +locate()
    }
    
    class Mode {
        Normal
        CommandExecution
    }
    
    class ProjectWizard {
        +window: Handle<UiNode>
        +name: String
        +style: Style
        +create()
        +cancel()
    }
    
    class UpgradeTool {
        +window: Handle<UiNode>
        +selected_version: Version
        +upgrade()
        +cancel()
    }
    
    class Settings {
        +projects: Vec<Project>
        +open_ide_command: CommandDescriptor
        +load()
        +save()
    }
    
    class Project {
        +manifest_path: PathBuf
        +name: String
        +hot_reload: bool
    }
    
    ProjectManager --> Mode
    ProjectManager --> Settings
    ProjectManager o-- ProjectWizard
    ProjectManager o-- UpgradeTool
    Settings o-- "many" Project
```

*Project Manager Architecture*

Sources: [project-manager/src/manager.rs:77-171](), [project-manager/src/manager.rs:337-786](), [project-manager/src/settings.rs:95-211]()

### Main Features

- **Project Creation**: Creates new projects using the Template Generator
- **Project Import**: Imports existing Fyrox projects
- **Project Editing**: Opens the Fyrox Editor for a selected project
- **Project Execution**: Runs the game without the editor
- **Project Management**: Allows locating, upgrading, or deleting projects
- **Settings Management**: Configures IDE integration and other preferences

### Project Wizard

The Project Wizard is a dialog that guides users through creating a new project. It allows setting:

- Project name
- Project path
- Project style (2D or 3D)
- Version control system (Git, Mercurial, Pijul, Fossil, or none)

Sources: [project-manager/src/project.rs:102-350]()

### Upgrade Tool

The Upgrade Tool allows updating a project's Fyrox engine version. Options include:

- Latest stable version
- Nightly version (from GitHub)
- Specific version by semver
- Local engine version (for development)

Sources: [project-manager/src/upgrade.rs:44-259]()

## Template Generator

The Template Generator is responsible for scaffolding new projects and maintaining existing ones. It can be used both through the Project Manager UI and as a standalone command-line tool.

```mermaid
flowchart TD
    subgraph "Template Generator Commands"
        Init["Init Command"]
        Script["Script Command"]
        Upgrade["Upgrade Command"]
    end
    
    subgraph "Project Structure Creation"
        Workspace["Create Workspace"]
        Game["Create Game Library"]
        GameDylib["Create Game DyLib"]
        Editor["Create Editor"]
        Executor["Create Executor"]
        WasmExecutor["Create WASM Executor"]
        AndroidExecutor["Create Android Executor"]
        Data["Create Data Directory"]
    end
    
    Init --> Workspace
    Workspace --> Game
    Workspace --> GameDylib
    Workspace --> Editor
    Workspace --> Executor
    Workspace --> WasmExecutor
    Workspace --> AndroidExecutor
    Workspace --> Data
    
    Script --> |"Adds script to"| Game
    Upgrade --> |"Updates version in"| Workspace
```

*Template Generator Workflow*

Sources: [template/src/main.rs:33-106](), [template/Cargo.toml:1-18]()

### Commands

1. **Init**: Creates a new project with the specified name and style
   ```
   fyrox-template init --name my_game --style 3d --vcs git
   ```

2. **Script**: Adds a new script to an existing project
   ```
   fyrox-template script --name MyScript
   ```

3. **Upgrade**: Updates a project's engine version
   ```
   fyrox-template upgrade --version latest
   ```

### Project Structure

A template-generated project includes the following components:

| Component | Description |
|-----------|-------------|
| `game` | Core game library containing game logic |
| `game-dylib` | Dynamic library wrapper for hot-reloading |
| `editor` | Editor integration for the game |
| `executor` | Standalone game runner |
| `executor-wasm` | WebAssembly build target |
| `executor-android` | Android build target |
| `data` | Directory for game assets and scenes |

Sources: [template/src/main.rs:79-106](), [template/README.md:1-50]()

## Build Tools

The Build Tools provide functionality for building and running Fyrox projects. They handle different build configurations, hot-reloading, and provide a UI for build progress.

```mermaid
classDiagram
    class BuildProfile {
        +name: String
        +build_commands: Vec<CommandDescriptor>
        +run_command: CommandDescriptor
        +build_and_run_queue()
        +debug()
        +release()
        +debug_hot_reloading()
        +release_hot_reloading()
        +debug_editor()
        +debug_editor_hot_reloading()
    }
    
    class CommandDescriptor {
        +command: String
        +args: Vec<String>
        +environment_variables: Vec<EnvironmentVariable>
        +make_command()
    }
    
    class EnvironmentVariable {
        +name: String
        +value: String
    }
    
    class BuildWindow {
        +window: Handle<UiNode>
        +log: Arc<Mutex<String>>
        +listen()
        +update()
        +reset()
    }
    
    BuildProfile o-- "many" CommandDescriptor
    CommandDescriptor o-- "many" EnvironmentVariable
```

*Build Tools Architecture*

Sources: [fyrox-build-tools/src/lib.rs:28-83](), [fyrox-build-tools/src/lib.rs:102-249](), [fyrox-build-tools/src/build.rs:62-238]()

### Build Profiles

Build profiles define how a project is built and run. Fyrox provides several pre-configured profiles:

| Profile | Description |
|---------|-------------|
| Debug | Standard debug build |
| Release | Optimized release build |
| Debug (HR) | Debug build with hot-reloading |
| Release (HR) | Release build with hot-reloading |
| Debug Editor | Debug build of the editor |
| Debug Editor (HR) | Debug build of the editor with hot-reloading |

Sources: [fyrox-build-tools/src/lib.rs:102-249]()

### Hot Reloading

Hot reloading allows code changes to be applied without restarting the application. This is implemented using dynamic libraries:

1. The game code is compiled as a dynamic library (`game_dylib`)
2. The executor loads this library at runtime
3. When code changes, the library is recompiled and reloaded

Sources: [template-core/src/lib.rs:476-520](), [fyrox-impl/src/engine/executor.rs:276-286]()

### Build Window

The Build Window provides a UI for displaying build progress and logs:

- Shows the current build command
- Displays build output in real-time
- Allows canceling the build process
- Indicates build success or failure

Sources: [fyrox-build-tools/src/build.rs:62-238]()

## Project Execution

Once a project is created, it can be executed in different ways:

```mermaid
flowchart TD
    subgraph "Project Execution Methods"
        Editor["Editor Mode"]
        Game["Game Mode"]
        HotReload["Hot Reload"]
    end
    
    subgraph "Execution Flow"
        BuildProcess["Build Process"]
        ExecutorProcess["Executor Process"]
        PluginLoading["Plugin Loading"]
        GameLoop["Game Loop"]
    end
    
    Editor --> BuildProcess
    Game --> BuildProcess
    HotReload --> BuildProcess
    
    BuildProcess --> ExecutorProcess
    ExecutorProcess --> PluginLoading
    PluginLoading --> GameLoop
    
    subgraph "Hot Reload Specifics"
        CompileDyLib["Compile DyLib"]
        LoadDyLib["Load DyLib at Runtime"]
        ReloadOnChange["Reload on Code Change"]
    end
    
    HotReload --> CompileDyLib
    CompileDyLib --> LoadDyLib
    LoadDyLib --> ReloadOnChange
```

*Project Execution Flow*

Sources: [fyrox-impl/src/engine/executor.rs:58-248](), [project-manager/src/manager.rs:882-904]()

### Executor

The Executor is responsible for running the game:

- Initializes the engine and graphics context
- Loads game plugins
- Manages the game loop
- Handles hot-reloading if enabled

The Executor can run in different modes:

1. **Normal Mode**: Standard execution with static linking
2. **Hot Reload Mode**: Dynamic linking with runtime reloading
3. **Headless Mode**: Execution without a window (for servers or tests)

Sources: [fyrox-impl/src/engine/executor.rs:58-248]()

## Integration with the Editor

Projects created with the Project Tools can be opened in the Fyrox Editor for scene editing and game development:

1. The Project Manager launches the Editor with the selected project
2. The Editor loads the game as a plugin
3. The game plugin provides custom objects, components, and behaviors
4. Changes made in the Editor are saved to files in the project's data directory

Sources: [template-core/src/lib.rs:404-474]()

## Command Line Usage

While the Project Manager provides a graphical interface, all operations can also be performed via command line:

### Template Generator

```
# Create a new project
fyrox-template init --name my_game --style 3d --vcs git

# Add a script
fyrox-template script --name MyController

# Upgrade engine version
fyrox-template upgrade --version latest
```

### Project Building

```
# Build in debug mode
cargo build --package executor

# Run in debug mode
cargo run --package executor

# Build with hot reloading
cargo build --package game_dylib --no-default-features --features dylib-engine --profile dev-hot-reload
cargo build --package executor --no-default-features --features dylib --profile dev-hot-reload

# Run with hot reloading
cargo run --package executor --no-default-features --features dylib --profile dev-hot-reload
```

Sources: [template/src/main.rs:35-106](), [fyrox-build-tools/src/lib.rs:134-208]()

## Settings Management

The Project Manager maintains settings that affect project management and creation:

- List of projects and their properties
- IDE integration command
- Editor preferences

Settings are stored in a configuration file in the user's application data directory.

Sources: [project-manager/src/settings.rs:92-166](), [project-manager/src/manager.rs:1050-1066]()

## Cross-Platform Support

The Project Tools support multiple platforms:

- **Desktop**: Windows, macOS, Linux
- **Web**: WebAssembly via the WASM executor
- **Mobile**: Android via the Android executor

Each platform has specific build configurations and runners.

Sources: [template-core/src/lib.rs:298-402](), [template-core/src/lib.rs:522-597]()

---

