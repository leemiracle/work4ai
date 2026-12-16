<!-- source: DeepWiki mcp.deepwiki.com · repo DenuvoSoftwareSolutions/SiMBA · page 5 Development Information · fetched 2026-11-16 -->

# Development Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides essential information for developers working on the SiMBA (Mixed Boolean-Arithmetic) codebase. It covers project structure, development environment setup, dependencies, and key development considerations. This page focuses on the technical aspects of setting up and maintaining the development environment.

For specific licensing terms and project setup details, see [License and Project Setup](#5.1).

## Project Structure and Organization

The SiMBA project follows a straightforward Python project structure with clear separation of concerns between core functionality, command-line interfaces, and supporting data files.

```mermaid
graph TD
    ROOT["SiMBA Repository Root"]
    
    subgraph "Core Python Modules"
        SIMPLIFY["simplify.py<br/>Main simplification engine"]
        CHECKER["check_linear_mba.py<br/>MBA validation module"]
        DATASET["simplify_dataset.py<br/>Batch processing module"]
    end
    
    subgraph "Data Files"
        TESTDATA["e1_2vars.txt<br/>e2_3vars.txt<br/>e3_4vars.txt<br/>e4_5vars.txt<br/>e5_4vars.txt"]
        EXAMPLES["example-expressions.txt"]
        BITWISE["bitwise_list_3vars.txt"]
    end
    
    subgraph "Documentation"
        README["README.md"]
        PAPER["paper.pdf"]
        SLIDES["slides.pdf"]
        VIDEO["video.mp4"]
    end
    
    subgraph "Development Config"
        LICENSE["LICENSE"]
        GITIGNORE[".gitignore"]
    end
    
    ROOT --> SIMPLIFY
    ROOT --> CHECKER
    ROOT --> DATASET
    ROOT --> TESTDATA
    ROOT --> EXAMPLES
    ROOT --> BITWISE
    ROOT --> README
    ROOT --> PAPER
    ROOT --> SLIDES
    ROOT --> VIDEO
    ROOT --> LICENSE
    ROOT --> GITIGNORE
```

**Sources:** [.gitignore:1-130](), [LICENSE:1-675]()

## Development Environment Configuration

The project uses standard Python development practices with specific configurations for managing development artifacts and dependencies.

### Python Environment Setup

The codebase is designed to work with Python 3 and includes comprehensive gitignore rules for managing Python-specific artifacts:

```mermaid
flowchart TD
    subgraph "Python Environment"
        PYTHON["Python 3.x"]
        VENV["Virtual Environment<br/>(.venv, venv/, env/)"]
        DEPS["Dependencies<br/>(Z3, standard library)"]
    end
    
    subgraph "Development Artifacts"
        PYCACHE["__pycache__/<br/>*.pyc files"]
        BYTECODE["*.py[cod]<br/>*$py.class"]
        BUILDS["build/<br/>dist/<br/>*.egg-info/"]
    end
    
    subgraph "IDE Support"
        SPYDER[".spyderproject<br/>.spyproject"]
        ROPE[".ropeproject"]
        MYPY[".mypy_cache/"]
    end
    
    subgraph "Testing"
        PYTEST[".pytest_cache/"]
        COVERAGE[".coverage<br/>htmlcov/"]
        HYPOTHESIS[".hypothesis/"]
    end
    
    PYTHON --> VENV
    VENV --> DEPS
    
    PYCACHE -.-> GITIGNORE_EXCLUDED
    BYTECODE -.-> GITIGNORE_EXCLUDED
    BUILDS -.-> GITIGNORE_EXCLUDED
    SPYDER -.-> GITIGNORE_EXCLUDED
    ROPE -.-> GITIGNORE_EXCLUDED
    MYPY -.-> GITIGNORE_EXCLUDED
    PYTEST -.-> GITIGNORE_EXCLUDED
    COVERAGE -.-> GITIGNORE_EXCLUDED
    HYPOTHESIS -.-> GITIGNORE_EXCLUDED
```

**Sources:** [.gitignore:1-130]()

### Git Configuration

The project includes a comprehensive `.gitignore` file that covers:

| Category | Files/Directories | Purpose |
|----------|-------------------|---------|
| Python bytecode | `__pycache__/`, `*.pyc`, `*.pyo` | Compiled Python files |
| Virtual environments | `venv/`, `.venv`, `env/` | Isolated Python environments |
| Build artifacts | `build/`, `dist/`, `*.egg-info/` | Package distribution files |
| IDE configurations | `.spyderproject`, `.ropeproject` | Editor-specific settings |
| Testing artifacts | `.pytest_cache/`, `.coverage` | Test execution results |
| Documentation builds | `docs/_build/` | Generated documentation |

**Sources:** [.gitignore:1-130]()

## Key Development Dependencies

The SiMBA system has specific external dependencies that developers need to understand:

```mermaid
graph LR
    subgraph "Core Dependencies"
        PYTHON3["Python 3.x"]
        Z3["Z3 SMT Solver"]
        REGEX["re module"]
        MATH["math module"]
    end
    
    subgraph "SiMBA Core Classes"
        SIMPLIFIER_CLASS["Simplifier class"]
        MBACHECKER_CLASS["MbaChecker class"]
        PARSER_FUNCS["Expression parsing functions"]
    end
    
    subgraph "External Integration"
        Z3_PYTHON["z3-solver Python package"]
        SMT_SOLVER["Z3 SMT solver binary"]
    end
    
    PYTHON3 --> SIMPLIFIER_CLASS
    PYTHON3 --> MBACHECKER_CLASS
    PYTHON3 --> PARSER_FUNCS
    
    Z3 --> Z3_PYTHON
    Z3_PYTHON --> SIMPLIFIER_CLASS
    Z3_PYTHON --> MBACHECKER_CLASS
    
    REGEX --> PARSER_FUNCS
    MATH --> SIMPLIFIER_CLASS
    
    SMT_SOLVER --> Z3_PYTHON
```

**Sources:** Based on architectural diagrams and system analysis

## Development Workflow Considerations

### Code Organization Patterns

The SiMBA codebase follows a modular architecture where each main Python file serves a specific purpose:

- **`simplify.py`**: Contains the core `Simplifier` class and main simplification algorithms
- **`check_linear_mba.py`**: Implements the `MbaChecker` class for validating linear MBA expressions
- **`simplify_dataset.py`**: Provides batch processing capabilities for datasets

### Testing and Verification

The project includes extensive test data files that developers should understand:

```mermaid
graph TB
    subgraph "Test Data Organization"
        E1["e1_2vars.txt<br/>2-variable expressions"]
        E2["e2_3vars.txt<br/>3-variable expressions"]
        E3["e3_4vars.txt<br/>4-variable expressions"]
        E4["e4_5vars.txt<br/>5-variable expressions"]
        E5["e5_4vars.txt<br/>4-variable expressions (alt)"]
    end
    
    subgraph "Verification Support"
        EXAMPLES["example-expressions.txt<br/>Basic examples"]
        BITWISE["bitwise_list_3vars.txt<br/>Lookup tables"]
    end
    
    subgraph "Testing Integration"
        Z3_VERIFY["Z3 verification calls"]
        TRUTH_TABLES["Truth table generation"]
    end
    
    E1 --> Z3_VERIFY
    E2 --> Z3_VERIFY
    E3 --> Z3_VERIFY
    E4 --> Z3_VERIFY
    E5 --> Z3_VERIFY
    
    EXAMPLES --> TRUTH_TABLES
    BITWISE --> TRUTH_TABLES
    
    Z3_VERIFY --> TRUTH_TABLES
```

**Sources:** Based on architectural diagrams and file structure analysis

## License and Legal Considerations

The SiMBA project is licensed under the GNU General Public License version 3 (GPL v3), which has important implications for development and distribution:

- **Copyleft License**: Any derivative works must also be licensed under GPL v3
- **Source Code Requirements**: Distributed binaries must include or provide access to source code
- **Patent Protection**: The license includes explicit patent protection clauses
- **No Warranty**: The software is provided "as is" without warranty

Key license sections relevant to developers:

| Section | Purpose | Developer Impact |
|---------|---------|------------------|
| Section 2 | Basic Permissions | Covers running, modifying, and propagating |
| Section 4 | Verbatim Copies | Requirements for distributing unmodified code |
| Section 5 | Modified Versions | Requirements for distributing modified code |
| Section 15-16 | Warranty Disclaimer | No warranty provided |

**Sources:** [LICENSE:1-675]()

## Development Environment Best Practices

### Virtual Environment Setup

Developers should use virtual environments to isolate dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### Required Dependencies

The core dependencies that need to be installed:

- `z3-solver`: Python bindings for the Z3 SMT solver
- Standard library modules: `re`, `math`, `sys`, `os`

### Development Workflow

1. **Environment Setup**: Create and activate virtual environment
2. **Dependency Installation**: Install Z3 and other required packages
3. **Code Modification**: Make changes to Python modules
4. **Testing**: Run against test datasets in data files
5. **Verification**: Use Z3 integration for equivalence checking

**Sources:** [.gitignore:104-111](), architectural diagrams

---

