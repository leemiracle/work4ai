<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr-management · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly-build.sh](.github/workflows/nightly-build.sh)
- [.github/workflows/nightly-build.yml](.github/workflows/nightly-build.yml)
- [.github/workflows/pyinstaller-build.yml](.github/workflows/pyinstaller-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/data/log.py](angrmanagement/data/log.py)
- [angrmanagement/logic/singleton.py](angrmanagement/logic/singleton.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
- [angrmanagement/resources/images/benchmark-icon.png](angrmanagement/resources/images/benchmark-icon.png)
- [angrmanagement/resources/images/error-icon.png](angrmanagement/resources/images/error-icon.png)
- [angrmanagement/resources/images/warning-icon.png](angrmanagement/resources/images/warning-icon.png)
- [angrmanagement/ui/widgets/qblock_code.py](angrmanagement/ui/widgets/qblock_code.py)
- [pyproject.toml](pyproject.toml)

</details>



This developer guide provides essential information for developers who want to contribute to or extend the angr-management codebase. It covers the development environment setup, code organization, building processes, contribution guidelines, and plugin development.

For user-focused documentation on how to use angr-management, see [Overview](#1).

## Development Setup and Structure

### Setting Up Your Development Environment

To begin developing for angr-management, you'll need to set up a proper development environment:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/angr/angr-management.git
   cd angr-management
   ```

2. **Install dependencies**:
   
   For a basic development environment:
   ```bash
   python -m pip install -e .
   ```
   
   For development with testing capabilities:
   ```bash
   python -m pip install -e .[testing]
   ```
   
   For plugin development or building releases:
   ```bash
   python -m pip install -e .[pyinstaller,binharness]
   ```

3. **Configure pre-commit hooks**:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

The project uses several pre-commit hooks to ensure code quality and consistency, including black for formatting, ruff for linting, and various checks for common issues.

Sources: [pyproject.toml:1-154](), [.pre-commit-config.yaml:1-139]()

### Code Organization

The angr-management codebase is organized as follows:

```
angr-management/
├── angrmanagement/         # Main package
│   ├── __init__.py         # Version and initialization
│   ├── config/             # Configuration system
│   ├── data/               # Data models 
│   ├── logic/              # Business logic
│   ├── plugins/            # Plugin system
│   ├── resources/          # UI resources (images, themes)
│   ├── ui/                 # UI components
│   └── utils/              # Utility functions
├── tests/                  # Test suite
├── screenshots/            # Screenshots for documentation
└── pyproject.toml          # Project configuration
```

Core components of the codebase are organized according to their functionality:

- **data/**: Contains the data model classes like `Instance` that wrap angr's analysis objects
- **logic/**: Contains the business logic for operations like disassembly analysis
- **ui/**: Contains the user interface components, views, and widgets
- **plugins/**: Contains built-in plugins and the plugin management system

## Development Architecture

The angr-management application follows a modular architecture that separates concerns between data, presentation, and processing:

### Component Architecture

```mermaid
graph TD
    subgraph "Core System"
        MainApp["MainApp"] --> MainWindow["MainWindow"]
        MainWindow --> Workspace["Workspace"]
        
        Workspace --> Instance["Instance"]
        Workspace --> JobManager["JobManager"]
        Workspace --> ViewManager["ViewManager"]
        Workspace --> PluginManager["PluginManager"]
        
        Instance --> Project["angr.Project"]
        Instance --> KnowledgeBase["KnowledgeBase"]
    end
    
    subgraph "UI Layer"
        ViewManager --> Views["Views"]
        Views --> |"Subclasses"| BaseView["BaseView"]
        BaseView --> |"Examples"| DisassemblyView["DisassemblyView"]
        BaseView --> |"Examples"| CodeView["CodeView"]
        BaseView --> |"Examples"| FunctionsView["FunctionsView"]
    end
    
    subgraph "Background Processing"
        JobManager --> |"Manages"| Job["Job"]
        Job --> |"Examples"| CFGGenerationJob["CFGGenerationJob"]
        Job --> |"Examples"| DecompileFunctionJob["DecompileFunctionJob"]
    end
    
    subgraph "Extension System"
        PluginManager --> |"Manages"| Plugin["BasePlugin"]
        Plugin --> |"Examples"| TraceViewerPlugin["TraceViewerPlugin"]
    end
```

Sources: [angrmanagement/__init__.py:1-15]()

### Observer Pattern

Data flow in angr-management follows an observer pattern where UI components subscribe to changes in the data model:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "UI Component"
    participant Instance as "Instance"
    participant Job as "Background Job"
    
    User->>UI: Requests action
    UI->>Instance: Modifies data
    Instance->>UI: Notifies of change
    UI->>Job: Schedules background task
    Job-->>Instance: Updates data
    Instance-->>UI: Notifies of change
    UI-->>User: Updates display
```

## Building and Packaging

angr-management can be packaged as a standalone application using PyInstaller for distribution to end users without requiring a Python installation.

### Building with PyInstaller

The repository contains a PyInstaller spec file (`angr-management.spec`) that defines how to build the standalone application:

```bash
# Install PyInstaller dependencies
pip install -e .[pyinstaller]

# Build the package
pyinstaller angr-management.spec
```

This creates a standalone application in the `dist/` directory.

Sources: [.github/workflows/nightly-build.sh:1-53](), [.github/workflows/pyinstaller-build.yml:1-146]()

### Automated Builds

The project uses GitHub Actions workflows to automate builds for multiple platforms:

1. **CI Builds**: Run on every pull request and push to master
2. **Nightly Builds**: Run daily to create nightly preview releases
3. **Release Builds**: Manually triggered to create official releases

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Workflow"]
    Push["Push to master"] --> CI
    
    Schedule["Daily Schedule"] --> Nightly["Nightly Build Workflow"]
    Nightly --> Build["Build packages"]
    Build --> Test["Test packages"]
    Test --> Deploy["Deploy to GitHub Releases"]
    
    Manual["Manual Trigger"] --> Release["Release Workflow"]
    Release --> ReleaseBuild["Build packages"]
    ReleaseBuild --> ReleaseTest["Test packages"]
    ReleaseTest --> ReleaseDeploy["Deploy to GitHub Releases"]
```

Sources: [.github/workflows/ci.yml:1-17](), [.github/workflows/nightly-build.yml:1-70](), [.github/workflows/release.yml:1-42]()

## Contributing

The angr-management project follows a structured contribution process to maintain code quality and ensure that changes integrate well with the existing codebase.

### Contribution Workflow

1. **Fork the repository** on GitHub
2. **Create a branch** for your feature or bug fix
3. **Make your changes**, following the code style guidelines
4. **Add tests** for new functionality
5. **Run pre-commit hooks** to ensure code quality
6. **Submit a pull request** to the main repository

### Code Style Guidelines

The project uses automated formatting and linting tools to maintain consistent code style:

- **Black**: For code formatting with a line length of 120 characters
- **Ruff**: For linting with various rules enabled
- **Type Annotations**: Python type hints are used throughout the codebase

Pre-commit hooks enforce these standards automatically when you commit your changes.

Sources: [pyproject.toml:105-143](), [.pre-commit-config.yaml:1-139]()

### Logging and Debugging

angr-management includes a logging system for debugging and diagnostics. This system allows messages from different components to be captured and displayed:

```python
# Example of using the logging system
import logging
logger = logging.getLogger(__name__)
logger.debug("Detailed debugging information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
```

The logs can be viewed in the application console as well as redirected to files for analysis.

Sources: [angrmanagement/data/log.py:1-103]()

## Plugin Development

The plugin system is one of the most powerful ways to extend angr-management. Plugins can add new views, integrate with existing views, add menu items, and implement additional functionality.

### Plugin Architecture

```mermaid
classDiagram
    class BasePlugin {
        +__init__(workspace)
        +setup()
        +teardown()
        +build_menus(category, menus)
        +handle_event(event_type, event)
    }
    
    class PluginDescription {
        +name: str
        +shortname: str
        +version: str
        +description: str
        +author: str
        +entrypoints: list
    }
    
    BasePlugin -- PluginDescription: described by
    
    class PluginManager {
        +load_plugins()
        +discover_plugins()
        +instance_plugin(plugin_cls)
    }
    
    PluginManager -- BasePlugin: manages
    
    class YourPlugin {
        +setup()
        +teardown()
    }
    
    BasePlugin <|-- YourPlugin: extends
```

Sources: [angrmanagement/plugins/plugin_description.py:1-105]()

### Creating a Plugin

To create a plugin for angr-management:

1. **Create a Python package** with the following structure:
   ```
   your_plugin/
   ├── __init__.py       # Plugin initialization
   ├── plugin.py         # Plugin implementation
   └── plugin.toml       # Plugin description
   ```

2. **Implement the plugin class** by subclassing `BasePlugin`:
   ```python
   from angrmanagement.plugins import BasePlugin
   
   class YourPlugin(BasePlugin):
       def __init__(self, workspace):
           super().__init__(workspace)
           # Initialize your plugin
           
       def setup(self):
           # Set up your plugin
           # Register event handlers, create UI components, etc.
           
       def teardown(self):
           # Clean up when the plugin is disabled
           
       def build_menus(self, category, menus):
           # Add menu items to the application
           
       def handle_event(self, event_type, event):
           # Handle events from the application
   ```

3. **Create a plugin.toml description file**:
   ```toml
   [meta]
   plugin_metadata_version = 0
   
   [plugin]
   name = "Your Plugin Name"
   shortname = "your_plugin"
   version = "0.1.0"
   description = "Description of your plugin"
   author = "Your Name"
   entrypoints = ["your_plugin.plugin.YourPlugin"]
   ```

4. **Install your plugin**:
   - For development: Place your plugin in a directory in `PYTHONPATH`
   - For distribution: Package your plugin and install it with pip

Sources: [angrmanagement/plugins/plugin_description.py:1-105]()

### Plugin Integration Points

Plugins can integrate with angr-management in several ways:

1. **Views**: Add new views to display data
2. **Menus**: Add items to the application's menus
3. **Events**: React to events in the application
4. **Data Processing**: Extend the analysis capabilities

Example plugin hooks:

| Hook | Purpose |
|------|---------|
| `setup()` | Initialize the plugin |
| `teardown()` | Clean up resources |
| `build_menus()` | Add menu items |
| `handle_event()` | React to events |
| `on_workspace_initialized()` | Called when workspace is ready |
| `on_binary_loaded()` | Called when a binary is loaded |

## Testing

angr-management uses pytest for testing. The test suite includes unit tests and integration tests to ensure the functionality of the application.

### Running Tests

To run the tests:

```bash
# Install testing dependencies
pip install -e .[testing]

# Run all tests
pytest

# Run tests in parallel
pytest -n auto

# Run specific tests
pytest tests/test_file.py
```

### Writing Tests

When adding new functionality, you should also add tests to ensure it works as expected:

1. **Unit tests**: Test individual components in isolation
2. **Integration tests**: Test interactions between components
3. **UI tests**: Test user interface components

Place your tests in the `tests/` directory, following the existing structure and naming conventions.

### Handling Multiple Processes

angr-management uses multiprocessing for background tasks. When testing code that involves multiple processes, be careful about shared resources and process synchronization:

```python
from angr.utils.mp import Initializer

# Example of multiprocessing-safe code
def function_to_run_in_subprocess(initializer, arg):
    # Initialize the subprocess environment
    initializer.initialize()
    
    # Your code here
    ...
```

Sources: [angrmanagement/logic/singleton.py:1-168]()

## Conclusion

This developer guide provides an overview of the angr-management development process and architecture. For more detailed information about specific components, refer to the source code and comments. The angr-management team welcomes contributions and is available to answer questions about the codebase.

If you encounter issues or have questions, please open an issue on the GitHub repository or join the angr community channels for assistance.

---

