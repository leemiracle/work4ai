<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 8 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [__init__.py](__init__.py)
- [houseStatic.py](houseStatic.py)

</details>



This document provides information for developers who want to contribute to House or extend its functionality. It covers the development environment setup, codebase structure, contribution guidelines, and key extension points within the system.

For information about House's overall system architecture, see [System Architecture](#3). For details about specific components and their APIs, see [Core Components](#4).

## Development Environment Setup

House requires a Python development environment with specific dependencies for dynamic mobile analysis. The development setup involves configuring both the Python backend and the Android device connection infrastructure.

### Prerequisites

House is built as a Flask web application with real-time communication capabilities. The core dependencies include:

| Component | Purpose | Location |
|-----------|---------|----------|
| Flask | Web application framework | [houseStatic.py:34]() |
| SocketIO | Real-time communication | Referenced in core modules |
| Frida | Dynamic instrumentation library | [houseStatic.py:27]() |
| Jinja2 | Template engine for script generation | [houseStatic.py:32]() |
| Colored | Terminal output formatting | [houseStatic.py:23-25]() |

The `.gitignore` configuration shows that the following directories are excluded from version control:
- `cache/` - Generated scripts and temporary files
- `config/` - User-specific configuration files
- `__pycache__/` - Python bytecode cache

### Development Workflow

```mermaid
graph TD
    A["Developer Clone Repository"] --> B["Setup Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Configure Android Device"]
    D --> E["Start Development Server"]
    E --> F["Make Code Changes"]
    F --> G["Test Changes"]
    G --> H["Submit Pull Request"]
    
    G --> I["Debug Issues"]
    I --> F
    
    H --> J["Code Review"]
    J --> K["Merge to Main"]
    
    K --> L["Update Documentation"]
```

**Development Workflow for House Contributors**

*Sources: .gitignore, AUTHORS, LICENSE*

## Code Architecture for Contributors

Understanding House's modular architecture is essential for effective contribution. The system follows a clear separation of concerns with well-defined interfaces between components.

### Core Module Dependencies

```mermaid
graph TB
    A["houseStatic.py"] --> B["System Constants & Imports"]
    A --> C["Error Handling Classes"]
    A --> D["dynamicHookOption Enum"]
    
    E["app.py"] --> A
    F["houseGlobal.py"] --> A
    G["houseSock.py"] --> A
    H["houseUtil.py"] --> A
    
    E --> I["Flask Routes & HTTP Handlers"]
    F --> J["Global State Management"]
    G --> K["SocketIO Event Handlers"]
    H --> L["Frida Integration & Script Management"]
    
    M["./scripts/"] --> N["Jinja2 Templates"]
    H --> N
    
    O["./cache/"] --> P["Generated Scripts"]
    H --> P
    
    Q["./config/"] --> R["JSON Configuration"]
    F --> R
```

**Module Dependency Graph for Development**

The `houseStatic.py` module serves as the foundation, providing shared constants and imports used throughout the system. Key constants include:

- `linebreak = "h0us3l1nebr3ak"` - Used for message formatting
- `codeblock = "h0us3bl0ck"` - Code block delimiter
- `delimiter = "h4oar3ud0ing"` - General delimiter for parsing

*Sources: houseStatic.py:46-48*

### Extension Points

```mermaid
graph LR
    A["Custom Scripts"] --> B["./scripts/ Templates"]
    C["New Frida Hooks"] --> D["houseUtil.py Functions"]
    E["UI Extensions"] --> F["Flask Routes in app.py"]
    G["Protocol Extensions"] --> H["SocketIO Events in houseSock.py"]
    
    I["Configuration Extensions"] --> J["./config/ JSON Files"]
    K["Custom Analysis"] --> L["dynamicHookOption Extensions"]
    
    B --> M["Script Generation Pipeline"]
    D --> N["Frida Integration Layer"]
    F --> O["Web Interface"]
    H --> P["Real-time Communication"]
```

**Key Extension Points for Developers**

*Sources: houseStatic.py:50-53*

## Contributing Guidelines

House is maintained under the MIT License by NCC Group, with contributions welcome from the community.

### Current Maintainers

According to the project's `AUTHORS` file:

| Role | Contributors |
|------|-------------|
| Creators | Hao Ke |
| Maintainers | Hao Ke |
| Contributors | (List available for additions) |

*Sources: AUTHORS:1-12*

### License Information

House is licensed under the MIT License (Copyright 2018 NCC Group). This allows for:

- Commercial and private use
- Modification and distribution
- Sublicensing
- No warranty or liability from original authors

The full license text is available in [LICENSE:1-21]().

*Sources: LICENSE:1-21*

### Code Style and Standards

The codebase follows several conventions visible in the existing modules:

1. **Import Organization**: Standard library imports, third-party imports, then local imports (as seen in `houseStatic.py`)
2. **Error Handling**: Standardized error formatting using the `colored` library
3. **Configuration Management**: JSON-based configuration with clear separation from code
4. **Template Usage**: Jinja2 templates for dynamic script generation

*Sources: houseStatic.py:23-41*

### Development Setup Commands

The `.gitignore` file indicates that certain files should be created locally during development:

```bash
# These directories will be created during development
mkdir cache/
mkdir config/

# Python cache files are automatically generated
# Backup files (*.bak, *.bak.js) are ignored
```

*Sources: .gitignore:7-11*

### Testing and Debugging

The system includes built-in debugging support through colored output formatting:

- `Error` - Red bold text for error messages
- `Info` - Green bold text for informational messages  
- `MightBeImportant` - Blue bold text for important notices

These constants are defined in [houseStatic.py:42-44]() and can be imported by test modules.

*Sources: houseStatic.py:42-44*

### Version Compatibility

House includes version-specific compatibility handling, particularly for HTML escaping:

```python
if sys.version_info >= (3, 8):
    import html as cgi
else:
    import cgi
```

Contributors should maintain this compatibility when making changes that affect different Python versions.

*Sources: houseStatic.py:37-40*

## Development Tools Integration

The project structure supports integration with common development tools:

- **IDE Support**: `.idea` files are gitignored for JetBrains IDEs
- **Package Management**: `Pipfile.lock` is ignored, suggesting Pipenv usage
- **Cross-platform**: `.DS_Store` files are ignored for macOS compatibility

*Sources: .gitignore:2-6*

---

