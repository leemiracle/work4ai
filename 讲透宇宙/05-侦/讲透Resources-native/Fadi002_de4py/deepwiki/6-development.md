<!-- source: DeepWiki mcp.deepwiki.com · repo Fadi002/de4py · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides essential information for developers who want to contribute to or modify the de4py codebase. It covers the development environment setup, project structure, and contribution workflow. For detailed information about the system architecture, see [Architecture](#6.1), for configuration system details, see [Configuration System](#6.2), and for information about native components, see [Native Components](#6.3).

## Development Environment Setup

Setting up a proper development environment is essential for working on de4py. The project has several dependencies that need to be installed before you can begin development.

### Prerequisites

- Python 3.6 or higher
- Git
- Visual Studio (for native components)
- Basic knowledge of Python and C/C++ (for native components)

### Installing Dependencies

All Python dependencies are listed in the requirements.txt file. You can install them using pip:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-10]()

### Development Dependencies

The main dependencies include:

| Dependency | Purpose |
|------------|---------|
| requests | HTTP requests handling |
| eel | Web-based GUI backend |
| psutil | Process and system utilities |
| pyinstaller | Creating standalone executables |
| py2exe | Alternative for executable creation |
| pycryptodome | Cryptographic functions |
| colorama | Terminal text coloring |
| xdis | Python bytecode handling |
| pypresence | Discord rich presence integration |

## Project Structure

The de4py project follows a modular architecture with distinct components handling different aspects of the deobfuscation and analysis process.

```mermaid
flowchart TD
    subgraph "Project Structure"
        Root["de4py/"] --- GUI["gui/"]
        Root --- Backend["backend/"]
        Root --- CLI["cli/"]
        Root --- API["api/"]
        Root --- Native["native/"]
        Root --- Helpers["helpers/"]
        Root --- Config["config/"]
        Root --- DeobfEngine["deobfuscator/"]
        Root --- Tests["tests/"]
        
        GUI --- WebFiles["web/"]
        GUI --- EelBridge["eel_bridge.py"]
        
        Backend --- CoreLogic["core.py"]
        Backend --- Utils["utils/"]
        
        DeobfEngine --- Detectors["detectors/"]
        DeobfEngine --- Deobfuscators["deobfuscators/"]
        
        Native --- PyShellDLL["pyshell.dll"]
        Native --- Injector["nativeinjector.exe"]
        
        API --- Endpoints["endpoints/"]
    end
```

### Key Directories and Files

| Directory/File | Description |
|----------------|-------------|
| gui/ | Contains the web-based GUI components and Eel bridge |
| backend/ | Core functionality and backend logic |
| deobfuscator/ | Deobfuscation engine, detectors, and implementations |
| native/ | Native DLL and injector for process manipulation |
| api/ | API system for programmatic access |
| cli/ | Command-line interface implementation |
| config/ | Configuration handling and settings |
| helpers/ | Utility functions and helper classes |
| tests/ | Unit and integration tests |

## Development Workflow

The following diagram illustrates the recommended development workflow for contributing to de4py:

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant G as "Git Repository"
    participant CI as "CI/CD Pipeline"
    participant R as "Review Process"
    
    D->>D: Setup Development Environment
    D->>G: Fork Repository
    D->>D: Create Feature Branch
    
    loop Development Cycle
        D->>D: Implement Features/Fixes
        D->>D: Run Local Tests
        D->>D: Document Changes
    end
    
    D->>G: Push Changes
    D->>G: Create Pull Request
    G->>CI: Trigger CI Checks
    CI->>R: Report Results
    R->>D: Provide Feedback
    
    alt Changes Approved
        R->>G: Merge Pull Request
    else Changes Requested
        R->>D: Request Modifications
        D->>D: Implement Requested Changes
        D->>G: Update Pull Request
    end
```

### Contribution Process

1. **Fork the Repository**: Create a personal fork of the de4py repository
2. **Create a Branch**: Make a branch for your feature or bugfix
3. **Implement Changes**: Develop your feature or fix
4. **Test Your Changes**: Ensure all tests pass
5. **Document Your Changes**: Update or add documentation as needed
6. **Submit a Pull Request**: Create a PR with a clear description of changes
7. **Review Process**: Address any feedback from code review

## Code Organization and Component Interactions

The following diagram shows how the main components of de4py interact with each other during development:

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Module"]
        CLI["CLI Module"]
    end
    
    subgraph "Core System"
        Backend["Backend Core"]
        DeobfEngine["Deobfuscator Engine"]
        PyShell["Python Shell"]
        FileAnalysis["File Analyzer"]
        BehaviorMon["Behavior Monitoring"]
    end
    
    subgraph "External Interfaces"
        APISystem["API System"]
        PluginSystem["Plugin System"]
    end
    
    GUI --> Backend
    CLI --> Backend
    
    Backend --> DeobfEngine
    Backend --> PyShell
    Backend --> FileAnalysis
    Backend --> BehaviorMon
    Backend --> PluginSystem
    
    APISystem --> Backend
    APISystem --> DeobfEngine
    APISystem --> PyShell
    
    PluginSystem --> DeobfEngine
    PluginSystem --> GUI
```

Sources: [README.md:12-62]()

## Plugin Development

De4py features a plugin system that allows developers to extend its functionality without modifying the core codebase.

### Plugin Types

1. **Theme Plugins**: Customize the appearance of the GUI
2. **Deobfuscator Plugins**: Add support for additional obfuscators

### Plugin Structure

```mermaid
graph TD
    subgraph "Plugin Development"
        Plugin["Plugin Package"]
        Plugin --> Manifest["manifest.json"]
        Plugin --> Main["main.py"]
        Plugin --> Resources["resources/"]
        
        Manifest --> MetaData["Plugin Metadata"]
        Main --> EntryPoint["Plugin Entry Point"]
        Main --> Hooks["System Hooks"]
        Resources --> Assets["Plugin Assets"]
    end
```

Plugins should adhere to the plugin API contracts defined by the system. For more information about creating plugins, see the [plugins repository](https://github.com/Fadi002/de4py-plugins-repo) mentioned in the README.

Sources: [README.md:53-56]()

## API Development

The API system allows developers to use de4py features in their own tools. When working with or extending the API, understanding the interaction patterns is important.

```mermaid
graph LR
    subgraph "API Development"
        APIClient["API Client"]
        APIEndpoints["API Endpoints"]
        CoreFeatures["Core Features"]
        
        APIClient --> APIEndpoints
        APIEndpoints --> DeobfAPI["Deobfuscator API"]
        APIEndpoints --> AnalyzerAPI["Analyzer API"]
        APIEndpoints --> PyshellAPI["Pyshell API"]
        
        DeobfAPI --> DeobfEngine["Deobfuscation Engine"]
        AnalyzerAPI --> FileAnalyzer["File Analysis Functions"]
        PyshellAPI --> ProcManip["Process Manipulation"]
    end
```

The API documentation can be found in the api/ directory of the repository, as mentioned in [README.md:58-60]().

Sources: [README.md:57-60]()

## Building the Project

De4py can be built into standalone executables using PyInstaller or py2exe, both listed in the requirements.

### Building Process

```mermaid
graph TD
    subgraph "Build Process"
        Source["Source Code"] --> Prep["Prepare Build Environment"]
        Prep --> CompileNative["Compile Native Components"]
        CompileNative --> PackagePython["Package Python Code"]
        PackagePython --> CreateExe["Create Executable"]
        CreateExe --> Package["Package Distribution"]
    end
```

## Testing Guidelines

When developing for de4py, it's important to test your changes thoroughly before submitting them. The project uses both unit tests and manual testing to ensure quality.

### Testing Workflow

```mermaid
graph LR
    subgraph "Testing Process"
        Dev["Development"] --> UnitTests["Unit Tests"]
        UnitTests --> IntegrationTests["Integration Tests"]
        IntegrationTests --> ManualTests["Manual Testing"]
        ManualTests --> Submit["Submit Changes"]
    end
```

### Test Areas

Ensure your changes are tested in the following areas:

1. **Deobfuscator Tests**: Verify deobfuscation works correctly with different obfuscators
2. **PyShell Tests**: Test process injection and interaction
3. **GUI Tests**: Verify UI changes work as expected
4. **CLI Tests**: Test command-line functionality
5. **API Tests**: Verify API endpoints function correctly

## Coding Standards

When contributing to de4py, please adhere to the following coding standards:

1. Follow PEP 8 for Python code style
2. Use meaningful variable and function names
3. Document your code with docstrings
4. Write unit tests for new functionality
5. Keep functions small and focused on a single task
6. Use consistent formatting

## Resources for Developers

- [Architecture](#6.1) - Detailed system architecture information
- [Configuration System](#6.2) - Configuration system details
- [Native Components](#6.3) - Documentation on native DLL and injector components
- [De4py Plugins Repository](https://github.com/Fadi002/de4py-plugins-repo) - Information about the plugin system

## Troubleshooting Common Development Issues

| Issue | Solution |
|-------|----------|
| Native component build failures | Ensure Visual Studio is properly configured with C++ development tools |
| Eel bridge errors | Check that all web files are present and the browser path is correct |
| Plugin loading issues | Verify plugin manifest format and compatibility with current API version |
| Deobfuscator detection problems | Check the detector implementation and sample test cases |
| PyShell injection failures | Ensure you have sufficient permissions and compatible target process architecture |

By following these guidelines, you can effectively contribute to the de4py project and help improve its capabilities for the reverse engineering community.

---

