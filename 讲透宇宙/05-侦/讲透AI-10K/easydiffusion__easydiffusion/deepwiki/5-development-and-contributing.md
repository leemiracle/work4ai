<!-- source: DeepWiki mcp.deepwiki.com · repo easydiffusion/easydiffusion · page 5 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/win_enable_long_filepaths.ps1](scripts/win_enable_long_filepaths.ps1)

</details>



This document provides guidance for developers who want to contribute to Easy Diffusion. It covers the setup of development environments, code style guidelines, and information on plugin development. For information about using Easy Diffusion as an end-user, see [Overview](#1).

## Getting Involved

Easy Diffusion is an open-source project that welcomes contributions. Before starting development work, consider joining the project's Discord server to discuss your ideas with the community.

```mermaid
flowchart TD
    A["Join Community"] --> B["Discord Server"]
    A --> C["GitHub Issues/PRs"]
    B --> D["Discuss Ideas"]
    C --> E["Find Tasks"]
    D --> F["Start Development"]
    E --> F
    F --> G["Submit PR"]
    G --> H["Code Review"]
    H --> I["Merge"]
```

Sources: [CONTRIBUTING.md:9-10]()

## Development Environment Setup

Setting up a proper development environment is essential for contributing to Easy Diffusion. The approach differs depending on whether you're working on UI changes or installer modifications.

### UI Development Environment (Frontend and Server)

To set up a development environment for UI changes:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Prod as "Production Install"
    participant Repo as "Git Repository"
    participant Browser as "Browser"

    Dev->>Prod: 1. Install Easy Diffusion normally
    Dev->>Prod: 2. Start and verify it works
    Dev->>Repo: 3. Clone repository
    Dev->>Prod: 4. Modify scripts to disable UI copying
    Dev->>Prod: 5. Delete existing UI folder
    Dev->>Prod: 6. Create symlink from repo UI to install
    Dev->>Prod: 7. Start the application
    Prod->>Browser: 8. View changes in browser
    Dev->>Repo: 9. Make and test changes
    Note over Dev,Browser: Changes in repo UI folder are instantly visible
```

Detailed steps:

1. Install Easy Diffusion using the normal installation process to a new location (e.g., `/projects/stable-diffusion-ui-archive`)
2. Start the newly installed application and verify you can view and generate images (typically at `localhost:9000`)
3. Clone the project repository (e.g., to `/projects/stable-diffusion-ui-repo`)
4. Edit the `on_env_start.sh` (or `.bat`) file in the installed version to comment out UI copying operations
5. Comment out the related UI copy line in `on_sd_start.sh` (or `.bat`)
6. Delete the current `ui` folder from the installed version
7. Create a symbolic link between your repository clone's `ui` folder and the application's `ui` folder
8. Run the application again and ensure the UI works properly

For symbolic link creation:
- Linux: `ln -s /path/to/repo/ui /path/to/install/ui`
- Windows: `mklink /J \path\to\install\ui \path\to\repo\ui`

Sources: [CONTRIBUTING.md:12-43]()

### Installer Development Environment

For developing installer changes:

```mermaid
flowchart TD
    A["Development Environment"] --> B{"Operating System?"}
    B -->|"Windows"| C["Develop on Windows"]
    B -->|"Linux"| D["Develop on Linux"]
    C --> E["Ensure NSIS plugins installed"]
    E --> F["Run build.bat"]
    D --> G["Run build.sh"]
    F --> H["Installer in dist folder"]
    G --> H
```

Key points:
- Build the Windows installer using Windows, and the Linux installer using Linux
- Don't use WSL for cross-platform builds; use a native environment or VM
- For Windows builds, ensure NSIS plugins are installed in the `nsis/Plugins` folder
- Run `build.bat` (Windows) or `build.sh` (Linux) to create the installer
- The built installer will be available in the `dist` folder

Sources: [CONTRIBUTING.md:45-51]()

## Project Structure for Developers

Understanding the codebase organization is crucial for effective contributions. Below is an overview of the key components developers should be familiar with:

```mermaid
graph TD
    subgraph "Development Components"
        UI["UI Components
        (HTML/CSS/JS)"]
        Server["Backend Server
        (Python/FastAPI)"]
        Engine["SD Engine Integration
        (sdkit)"]
        Install["Installation Scripts
        (Batch/Shell)"]
        Plugins["Plugin System"]
    end
    
    UI --> Server
    Server --> Engine
    Plugins --> UI
    Plugins --> Server
    
    subgraph "Development Areas"
        FrontEnd["Frontend Development
        (UI/UX)"]
        BackEnd["Backend Development
        (Server APIs)"]
        PluginDev["Plugin Development"]
        InfraTools["Infrastructure
        (Build/Install)"]
    end
    
    FrontEnd --> UI
    BackEnd --> Server
    BackEnd --> Engine
    PluginDev --> Plugins
    InfraTools --> Install
```

### Key Development Areas

| Area | Description | Primary Technologies | Main Files |
|------|-------------|---------------------|------------|
| Frontend | UI components, user interactions, styling | HTML, CSS, JavaScript | `ui/` directory |
| Backend Server | API endpoints, task processing, image generation | Python, FastAPI | `server.py`, API handlers |
| Plugin System | Extensions for UI and server functionality | JavaScript, Python | Plugin interface files |
| Installation | Build scripts, environment setup | Batch, Shell, Python | `scripts/` directory |

## Contributing Guidelines

When contributing to Easy Diffusion, please follow these guidelines:

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes, following the code style guidelines
3. Update documentation as needed
4. Update `CHANGES.md` to document your changes
5. Submit a pull request against the main repository
6. Respond to any feedback during code review

Sources: [CONTRIBUTING.md:43]()

### Windows Long Filepath Support

For Windows developers, it's recommended to enable long filepath support to avoid issues with deeply nested directories:

```mermaid
graph LR
    A["Windows Developer"] --> B["Run PowerShell as Administrator"]
    B --> C["Execute win_enable_long_filepaths.ps1"]
    C --> D["Long paths enabled in registry"]
```

This script sets the `LongPathsEnabled` registry value to `1`, allowing Windows to handle longer file paths that may occur in development.

Sources: [scripts/win_enable_long_filepaths.ps1:1-2]()

## Plugin Development

Easy Diffusion supports several types of plugins that extend functionality without modifying core code.

```mermaid
graph TD
    subgraph "Plugin Types"
        UI["UI Plugins"]
        Server["Server Plugins"]
        Modifiers["Image Modifiers"]
    end
    
    subgraph "Plugin Architecture"
        Registration["Plugin Registration"]
        Interface["Plugin Interface"]
        Execution["Plugin Execution"]
    end
    
    UI --> Registration
    Server --> Registration
    Modifiers --> Registration
    
    Registration --> Interface
    Interface --> Execution
    
    subgraph "Development Workflow"
        Create["Create Plugin Files"]
        Place["Place in Plugin Directory"]
        Test["Test Plugin Functionality"]
        Package["Package for Distribution"]
    end
    
    Create --> Place
    Place --> Test
    Test --> Package
```

### Plugin Types

| Type | Purpose | Implementation |
|------|---------|----------------|
| UI Plugins | Add new UI elements and features | JavaScript modules in UI |
| Server Plugins | Add new server-side functionality | Python modules for server |
| Image Modifiers | Add new image processing options | Special UI plugins with predefined structure |

### Plugin Development Workflow

1. Identify which type of plugin you want to create
2. Create the necessary files according to the plugin architecture
3. Place the plugin in the appropriate directory structure
4. Test the plugin functionality
5. Package the plugin for distribution to users

Developing a plugin requires understanding both the UI architecture and the server's API endpoints. For UI plugins, focus on the frontend code in the `ui/` directory. For server plugins, examine the API definition and handler functions.

## Code Style and Formatting

To maintain code quality and consistency, Easy Diffusion follows specific coding standards:

- **Python Code**: Follow PEP 8 style guidelines
- **JavaScript**: Use consistent indentation (2 spaces) and modern ES6+ syntax
- **HTML/CSS**: Use semantic markup and maintainable CSS
- **Documentation**: Keep code comments up-to-date and document public interfaces

Before submitting code, ensure it's properly formatted and passes any linting rules the project has established.

---

