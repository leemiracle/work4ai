<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/cutter · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.lgtm.yml](.lgtm.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/apidoc.py](docs/apidoc.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/contributing/code/ide-setup.rst](docs/source/contributing/code/ide-setup.rst)

</details>



This guide provides essential information for developers who want to contribute to Cutter. It covers setting up a development environment, building the project, code style requirements, and contribution workflow.

## Prerequisites

Before you start developing Cutter, you should have:

- A C++ development environment
- Git for version control
- Familiarity with Qt framework (version 5.9 or higher)
- Basic understanding of CMake build system

For detailed installation of these tools, see [Building and Installation](#1.1).

## Getting the Source Code

To get the Cutter source code, clone the repository with its submodules:

```bash
git clone --recurse-submodules https://github.com/rizinorg/cutter
cd cutter
```

The `--recurse-submodules` flag is essential as Cutter uses rizin as a submodule.

Sources: [README.md:16-22]()

## Development Environment Setup

Cutter can be developed using various IDEs. The project provides support files for several popular options.

### IDE Recommendations

```mermaid
flowchart LR
    subgraph "Development Environments"
        QtCreator["Qt Creator<br>Native Qt Integration"]
        VSCode["Visual Studio Code<br>Cross-platform"]
        CLion["CLion<br>JetBrains IDE"]
        VS["Visual Studio<br>Windows-focused"]
    end
    
    subgraph "IDE Features"
        UI["UI/.ui Editing"]
        Formatting["Code Formatting<br>clang-format"]
        CMake["CMake Integration"]
        QtDebug["Qt Type Debugging"]
    end
    
    QtCreator --> UI
    QtCreator --> Formatting
    QtCreator --> CMake
    QtCreator --> QtDebug
    
    VSCode --> Formatting
    VSCode --> CMake
    
    CLion --> Formatting
    CLion --> CMake
    CLion --> QtDebug
    
    VS --> Formatting
    VS --> CMake
    VS --> QtDebug
```

For detailed IDE setup instructions, see the dedicated documentation at [docs/source/contributing/code/ide-setup.rst](). The document covers:

- Qt Creator configuration
- Visual Studio Code setup with recommended extensions
- CLion configuration
- Visual Studio setup on Windows

Sources: [docs/source/contributing/code/ide-setup.rst:1-201]()

## Building Cutter

### Basic Build Process

For a quick development build:

```bash
# Linux/macOS
cmake -B build
cmake --build build

# Windows (PowerShell)
cmake -B build
cmake --build build
```

### CMake Configuration Options

The most important CMake options for development are:

| Option | Description | Default |
|--------|-------------|---------|
| `CUTTER_USE_BUNDLED_RIZIN` | Build with rizin from submodule | ON |
| `CUTTER_ENABLE_PYTHON` | Enable Python support | OFF |
| `CUTTER_ENABLE_PYTHON_BINDINGS` | Generate Python bindings | OFF |
| `CUTTER_ENABLE_GRAPHVIZ` | Enable Graphviz for graphs | ON |
| `CUTTER_ENABLE_KSYNTAXHIGHLIGHTING` | Use KSyntaxHighlighting | ON |
| `CUTTER_QT` | Qt major version to use (5 or 6) | 6 |

For development, the recommended configuration is:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug
```

For a complete list of build options, see [Building](#1.1).

Sources: [docs/source/building.rst:98-126](), [docs/source/building.rst:248-280]()

## Code Style and Formatting

Cutter uses clang-format to maintain consistent code style. The configuration is defined in the `_clang-format` file in the repository root.

### Using clang-format

All code contributions must be formatted according to the project's style. You can use clang-format directly or through IDE integrations:

```bash
# Format a specific file
clang-format -i path/to/file.cpp

# Format all files modified in your branch
python scripts/clang-format.py
```

The CI system automatically checks code formatting, and PRs with incorrect formatting will fail.

```mermaid
flowchart TD
    A["Write Code"] --> B["Format with clang-format"]
    B --> C["Commit Changes"]
    C --> D["Push to GitHub"]
    D --> E["CI Checks Formatting"]
    E -->|"Format OK"| F["Review Process"]
    E -->|"Format Issues"| G["Fix Formatting"]
    G --> C
```

Sources: [.github/workflows/linter.yml:1-62]()

## Continuous Integration

Cutter uses GitHub Actions for continuous integration. Understanding the CI process helps ensure your changes pass all checks.

### CI Workflows

The following CI workflows run on every pull request:

1. **Build Tests** - Builds Cutter on multiple platforms (Linux, macOS, Windows)
2. **Linter** - Checks code formatting using clang-format
3. **Coverity Scan** - Performs static analysis (runs on schedule, not per PR)
4. **Documentation** - Builds and deploys documentation (on merge to dev)
5. **Plugin Tests** - Verifies plugin compatibility

### Build Matrix

Cutter is tested on various configurations:

| Platform | Qt Versions | Build Types |
|----------|-------------|-------------|
| Linux    | 5, 6        | Regular, System deps |
| macOS    | 6           | x86_64, arm64 |
| Windows  | 6           | MSVC |

Sources: [.github/workflows/ci.yml:22-575](), [.github/workflows/linter.yml:1-62](), [.github/workflows/coverity-scan.yml:1-66](), [.github/workflows/docs.yml:1-33]()

## Project Structure

Understanding the project structure helps navigate the codebase efficiently.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Cutter Root"]
        Src["src/<br>Source Code"]
        Rizin["rizin/<br>Rizin Submodule"]
        Docs["docs/<br>Documentation"]
        Tests["test/<br>Tests"]
        Scripts["scripts/<br>Build Scripts"]
        GitHub[".github/<br>CI Workflows"]
    end
    
    Root --> Src
    Root --> Rizin
    Root --> Docs
    Root --> Tests
    Root --> Scripts
    Root --> GitHub
    
    subgraph "Source Code Organization"
        Core["core/<br>Core Components"]
        Widgets["widgets/<br>UI Widgets"]
        Dialogs["dialogs/<br>Dialog Windows"]
        Menus["menus/<br>Menu Items"]
        Common["common/<br>Utilities"]
        Plugins["plugins/<br>Plugin System"]
    end
    
    Src --> Core
    Src --> Widgets
    Src --> Dialogs
    Src --> Menus
    Src --> Common
    Src --> Plugins
```

### Key Components

1. **CutterCore** - Bridge between Cutter UI and rizin
2. **MainWindow** - Main application window and UI management
3. **Widgets** - Specialized widgets for different aspects of reverse engineering
4. **Plugins** - Native and Python plugin system

Sources: [README.md:1-64]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant D as Developer
    participant G as GitHub
    participant CI as CI System
    participant M as Maintainers
    
    D->>D: Fork repository
    D->>D: Clone locally
    D->>D: Create feature branch
    D->>D: Make changes
    D->>D: Run clang-format
    D->>D: Build and test locally
    D->>G: Push branch
    D->>G: Create Pull Request
    G->>CI: Trigger CI workflows
    CI->>G: Report results
    G->>M: Notify of PR
    M->>G: Review code
    alt Changes requested
        M->>D: Request changes
        D->>D: Make revisions
        D->>G: Update PR
        G->>CI: Re-trigger CI
    else Approved
        M->>G: Approve and merge
    end
```

### Steps to Contribute

1. **Fork and Clone**
   - Fork the repository on GitHub
   - Clone your fork locally
   - Set up upstream remote

2. **Create a Feature Branch**
   - Always create a new branch for your changes
   - Use descriptive branch names

3. **Make Your Changes**
   - Follow the code style guidelines
   - Ensure your code builds without warnings
   - Add tests if applicable

4. **Submit a Pull Request**
   - Push your branch to your fork
   - Create a pull request against the `dev` branch
   - Describe your changes thoroughly
   - Reference any related issues

5. **Address Review Feedback**
   - Make requested changes
   - Respond to comments
   - Re-push to update the PR

Sources: [README.md:43-44]()

## Building and Packaging

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build System"
        CMake["CMake<br>Build Configuration"]
        Meson["Meson<br>For Rizin"]
        Ninja["Ninja<br>Build Tool"]
        Deps["fetch_deps.sh<br>Dependencies"]
    end
    
    subgraph "Source Files"
        CppFiles["C++ Source Files"]
        Headers["Header Files"]
        UIFiles["Qt UI Files"]
        Resources["Resources"]
    end
    
    subgraph "Build Products"
        Binary["Cutter Binary"]
        Plugins["Plugin Libraries"]
        Packages["Distribution Packages<br>AppImage/DMG/ZIP"]
    end
    
    Source["Source Code"] --> CppFiles
    Source --> Headers
    Source --> UIFiles
    Source --> Resources
    
    CMake --> Deps
    CMake --> Meson
    CMake --> Ninja
    
    CppFiles --> Ninja
    Headers --> Ninja
    UIFiles --> Ninja
    Resources --> Ninja
    
    Ninja --> Binary
    Ninja --> Plugins
    
    Binary --> Packages
    Plugins --> Packages
```

### Creating Packages

The project supports creating packages for different platforms:

- **Linux**: AppImage
- **Windows**: ZIP archive
- **macOS**: DMG image

The packaging process is automated in CI but can be run locally:

```bash
# Linux AppImage
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON -DCUTTER_APPIMAGE_BUILD=ON
cmake --build build
cmake --build build --target package

# macOS DMG
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON
cmake --build build
cmake --build build --target package

# Windows ZIP
cmake -B build -DCUTTER_ENABLE_PACKAGING=ON
cmake --build build
cmake --build build --target package
```

Sources: [.github/workflows/ci.yml:22-575](), [docs/source/building.rst:136-160]()

## Plugin Development

Cutter supports both native C++ plugins and Python plugins. When developing Cutter itself, understanding the plugin architecture is important as it defines extensible interfaces in the core code.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Plugin System"
        IPlugin["CutterPlugin<br>Interface"]
        CPP["Native C++ Plugins"]
        Python["Python Plugins"]
        Manager["CutterPluginManager"]
    end
    
    subgraph "Plugin Types"
        DecompilerPlugin["DecompilerPlugin"]
        AnalysisPlugin["AnalysisPlugin"]
        CorePlugin["CorePlugin"]
        UIPlugin["UIPlugin"]
    end
    
    IPlugin --> DecompilerPlugin
    IPlugin --> AnalysisPlugin
    IPlugin --> CorePlugin
    IPlugin --> UIPlugin
    
    CPP --> IPlugin
    Python --> IPlugin
    
    Manager --> CPP
    Manager --> Python
```

For details on plugin development, see the dedicated documentation in the Cutter repository.

Sources: [README.md:47-54]()

## Documentation

### Building Documentation

The documentation is built using Sphinx:

```bash
# Install dependencies
pip install -U sphinx breathe sphinx-rtd-theme recommonmark

# Build docs
cd docs
make html
```

The generated documentation will be available in `docs/build/html`.

Sources: [.github/workflows/docs.yml:1-33](), [docs/.gitignore:1-5](), [docs/apidoc.py:1-136]()

## Troubleshooting

### Common Development Issues

- **CMake can't find Qt**: Specify Qt path using `-DCMAKE_PREFIX_PATH=/path/to/qt`
- **Rizin libraries not found**: Use `-DCUTTER_USE_BUNDLED_RIZIN=ON` or add Rizin to `LD_LIBRARY_PATH`
- **Build errors after updating**: Try cleaning the build directory or updating submodules

For more detailed troubleshooting, see [Building](#1.1).

Sources: [docs/source/building.rst:286-350]()

---

