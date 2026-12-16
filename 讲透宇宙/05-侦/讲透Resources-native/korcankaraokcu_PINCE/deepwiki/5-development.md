<!-- source: DeepWiki mcp.deepwiki.com · repo korcankaraokcu/PINCE · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GUI/ui_to_py.sh](GUI/ui_to_py.sh)
- [README.md](README.md)
- [compile_ts.sh](compile_ts.sh)
- [fix_ts.py](fix_ts.py)

</details>



This document provides a comprehensive guide for developers working on the PINCE codebase, covering build processes, testing frameworks, and development workflows. It focuses on the technical infrastructure that supports PINCE development rather than end-user functionality.

For information about the core architecture and library design, see [Core Architecture](#3). For GUI-specific development patterns, see [GUI Development](#5.5).

## Development Workflow Overview

PINCE employs a structured development workflow that integrates build automation, testing, and deployment processes. The following diagram illustrates the key development components and their relationships:

**PINCE Development Workflow**

```mermaid
graph TB
    subgraph "Source Management"
        SRC["Source Files"]
        UI_FILES["Qt Designer .ui Files"]
        TS_FILES["Translation .ts Files"]
    end
    
    subgraph "Build Scripts"
        UI_TO_PY["ui_to_py.sh<br/>UI Compilation"]
        COMPILE_TS["compile_ts.sh<br/>Translation Compilation"]
        INSTALL["install.sh<br/>Environment Setup"]
    end
    
    subgraph "Testing Infrastructure"
        RUN_TESTS["run_tests.py<br/>Test Runner"]
        TEST_MODULES["Unit Test Modules<br/>debugcore_tests<br/>utils_tests<br/>guiutils_tests"]
    end
    
    subgraph "Documentation"
        BUILD_HTML["build_html.sh<br/>HTML Generation"]
        INSTALL_SPHINX["install_sphinx.sh<br/>Sphinx Setup"]
        SPHINX_DOCS["Sphinx Documentation"]
    end
    
    subgraph "Virtual Environment"
        VENV[".venv<br/>Python Environment"]
    end
    
    SRC --> UI_TO_PY
    UI_FILES --> UI_TO_PY
    TS_FILES --> COMPILE_TS
    
    UI_TO_PY --> VENV
    COMPILE_TS --> VENV
    INSTALL --> VENV
    
    RUN_TESTS --> TEST_MODULES
    RUN_TESTS --> VENV
    
    BUILD_HTML --> SPHINX_DOCS
    INSTALL_SPHINX --> SPHINX_DOCS
    BUILD_HTML --> VENV
    INSTALL_SPHINX --> VENV
```

Sources: [compile_ts.sh:1-40](), [GUI/ui_to_py.sh:1-18](), [CONTRIBUTING.md:1-120]()

## Build System Components

The PINCE build system consists of several shell scripts that handle different aspects of the compilation and setup process. All build scripts require the virtual environment to be properly initialized through `install.sh`. For details, see [Build System](#5.1).

### UI Compilation Process

The `ui_to_py.sh` script converts Qt Designer `.ui` files into Python modules using `pyuic6`. The script processes all UI files in the main GUI directory and widget subdirectories:

```bash
for uifile in *.ui Widgets/*/Form/*.ui
do
	pyfile="${uifile%.ui}.py"
	pyuic6 "$uifile" -o "$pyfile"
done
```

This automated conversion ensures that GUI layouts designed in Qt Designer are properly integrated into the Python codebase.

Sources: [GUI/ui_to_py.sh:13-17]()

### Translation Compilation

The translation system uses `compile_ts.sh` to manage internationalization files. The script validates locale support and processes translation files. It uses `pylupdate6` to extract translatable strings from UI files and `tr/tr.py`. A custom `fix_ts.py` script post-processes the translation files to set the locale and zero out line numbers to keep git history clean. For details, see [Internationalization](#5.4).

Sources: [compile_ts.sh:27-28](), [fix_ts.py:1-29]()

## Testing Infrastructure

PINCE includes a testing framework built around Python's `unittest` module. The current infrastructure covers core `libpince` modules and GUI utilities. For details, see [Testing Framework](#5.2).

**Testing System Architecture**

```mermaid
graph TB
    subgraph "Test Runner"
        RUN_TESTS["run_tests.py<br/>Main Test Controller"]
    end
    
    subgraph "Test Modules"
        DEBUGCORE_TESTS["tests.debugcore_tests<br/>Core Debugging Tests"]
        UTILS_TESTS["tests.utils_tests<br/>Utility Function Tests"]
        GUIUTILS_TESTS["tests.guiutils_tests<br/>GUI Utility Tests"]
    end
    
    subgraph "Test Dependencies"
        UNITTEST["unittest.main()"]
        LIBPINCE["libpince modules"]
    end
    
    RUN_TESTS --> DEBUGCORE_TESTS
    RUN_TESTS --> UTILS_TESTS  
    RUN_TESTS --> GUIUTILS_TESTS
    
    DEBUGCORE_TESTS --> UNITTEST
    UTILS_TESTS --> UNITTEST
    GUIUTILS_TESTS --> UNITTEST
    
    DEBUGCORE_TESTS --> LIBPINCE
```

Sources: [CONTRIBUTING.md:48-50](), [README.md:3-5]()

## CI/CD & Automation

PINCE uses GitHub Actions for various automation tasks, including building documentation and packaging. For details, see [CI/CD & Automation](#5.3).

- **Documentation**: Sphinx is used to generate documentation from Google-style docstrings. The `build_docs.yml` workflow automates this on the `gh-pages` branch.
- **Packaging**: AppImages are created via `ci/package.sh` and deployed using `release_appimage.yml`.

Sources: [CONTRIBUTING.md:89-95](), [README.md:49-56]()

## GUI Development Patterns

GUI development in PINCE follows a modular pattern to manage complexity. The `GUI/` directory is structured to separate Designer forms from logic. For details, see [GUI Development](#5.5).

| Pattern Component | Description |
| :--- | :--- |
| **Form/Logic** | `.ui` files are compiled to `.py`, and logic is kept in separate classes. |
| **States** | Global state management located in `GUI/States/`. |
| **Utils** | Shared GUI utilities in `GUI/Utils/guiutils.py`. |

Sources: [CONTRIBUTING.md:23-37]()

## Development Environment Requirements

All development scripts share a common pattern for virtual environment validation. Each script checks for the existence of `.venv/bin/activate` and sources it before executing operations:

```bash
venv_activator=".venv/bin/activate"
if [ -f "$venv_activator" ]; then
	. "$venv_activator"
else
	echo "ERROR: Virtual environment not found, please use install.sh to install PINCE first"
	exit
fi
```

Sources: [compile_ts.sh:5-11](), [GUI/ui_to_py.sh:5-11]()

---

