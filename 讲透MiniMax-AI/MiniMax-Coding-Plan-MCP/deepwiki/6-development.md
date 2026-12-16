<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 6 Development · fetched 2026-12-14 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive guide for developers who want to contribute to or modify the `minimax-coding-plan-mcp` project. It covers local development environment setup, running the server in development mode, testing strategies, code quality tooling, and the build/deployment process.

For information about configuring the MCP server for end users, see [Configuration](#2.2). For details on the internal server architecture, see [Core Server Architecture](#3).

---

## Overview

The `minimax-coding-plan-mcp` project uses modern Python development tooling centered around the `uv` package manager. The development workflow emphasizes code quality through automated linting, formatting, and testing, with minimal setup required for contributors.

**Key Development Components:**

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `uv` | Fast Python package manager | [pyproject.toml:1-52]() |
| `fastmcp` | Development server with hot reload | [pyproject.toml:37]() |
| `pytest` | Testing framework | [pyproject.toml:38-39](), [pyproject.toml:48-51]() |
| `ruff` | Linting and formatting | [pyproject.toml:36]() |
| `pre-commit` | Git hooks for quality checks | [pyproject.toml:35]() |
| `twine` | PyPI package upload | [pyproject.toml:40]() |
| `build` | Package building | [pyproject.toml:41]() |

**Sources:** [pyproject.toml:1-52](), [uv.lock:1-1000]()

---

## Development Workflow

```mermaid
flowchart TB
    subgraph "Initial Setup"
        Clone["Clone Repository"]
        SetupEnv["Run scripts/setup.sh"]
        InstallDeps["uv installs dependencies<br/>from pyproject.toml"]
        PreCommit["Install pre-commit hooks"]
    end
    
    subgraph "Development Loop"
        CodeChange["Modify Source Code<br/>minimax_mcp/*.py"]
        DevServer["Run scripts/dev.sh<br/>uvx --extra dev fastmcp dev"]
        HotReload["fastmcp auto-reloads<br/>on file changes"]
        Test["Run scripts/test.sh<br/>pytest with coverage"]
    end
    
    subgraph "Quality Checks"
        GitCommit["git commit"]
        PreCommitRun["pre-commit runs<br/>ruff check & format"]
        PassFail{Checks Pass?}
        FixIssues["Fix linting issues"]
    end
    
    subgraph "Build & Deploy"
        BuildPkg["scripts/build.sh<br/>uv build"]
        DistPkg["dist/ artifacts created"]
        DeployTest["scripts/deploy.sh<br/>twine upload --repository testpypi"]
        DeployProd["twine upload --repository pypi"]
    end
    
    Clone --> SetupEnv
    SetupEnv --> InstallDeps
    InstallDeps --> PreCommit
    PreCommit --> CodeChange
    
    CodeChange --> DevServer
    DevServer --> HotReload
    HotReload --> Test
    Test --> CodeChange
    
    CodeChange --> GitCommit
    GitCommit --> PreCommitRun
    PreCommitRun --> PassFail
    PassFail -->|No| FixIssues
    FixIssues --> GitCommit
    PassFail -->|Yes| BuildPkg
    
    BuildPkg --> DistPkg
    DistPkg --> DeployTest
    DeployTest --> DeployProd
    
    style DevServer fill:#e1f5ff
    style PreCommitRun fill:#fff3cd
    style BuildPkg fill:#d4edda
```

This diagram illustrates the complete developer journey from initial repository clone through quality checks to package deployment.

**Sources:** [pyproject.toml:1-52](), [scripts/dev.sh:1-2]()

---

## Development Environment Setup

Detailed setup instructions are covered in [Development Environment Setup](#6.1). The setup process involves:

1. **Installing `uv` Package Manager** - The project uses `uv` for fast dependency resolution
2. **Creating Virtual Environment** - Isolated Python environment via `.venv`
3. **Installing Dependencies** - Both runtime and development dependencies from `pyproject.toml`
4. **Pre-commit Hook Installation** - Automated quality checks on commits

### Dependency Graph

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        MCP["mcp[cli]>=1.6.0"]
        Dotenv["python-dotenv>=1.0.1"]
        Requests["requests>=2.31.0"]
    end
    
    subgraph "Development Dependencies"
        PreCommitPkg["pre-commit>=3.6.2"]
        Ruff["ruff>=0.3.0"]
        FastMCPDev["fastmcp>=0.4.1"]
        Pytest["pytest>=8.0.0"]
        PytestCov["pytest-cov>=4.1.0"]
        Twine["twine>=6.1.0"]
        Build["build>=1.0.3"]
    end
    
    subgraph "Server Runtime"
        ServerPy["minimax_mcp/server.py"]
        ClientPy["minimax_mcp/client.py"]
        UtilsPy["minimax_mcp/utils.py"]
    end
    
    ServerPy --> MCP
    ServerPy --> Dotenv
    ClientPy --> Requests
    
    FastMCPDev -.-> MCP
    PreCommitPkg -.-> Ruff
    Pytest -.-> PytestCov
    
    style FastMCPDev fill:#e1f5ff
    style Pytest fill:#e1f5ff
    style Ruff fill:#fff3cd
```

The project separates runtime dependencies (required for server operation) from development dependencies (optional, for contributors).

**Sources:** [pyproject.toml:24-42]()

---

## Running in Development Mode

Full details in [Running in Development Mode](#6.2). The development server is launched via:

```bash
scripts/dev.sh
```

This script executes: [scripts/dev.sh:2]()
```bash
uv run --extra dev fastmcp dev minimax_mcp/server.py
```

### Development Server Architecture

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as scripts/dev.sh
    participant UV as uv Package Manager
    participant FastMCP as fastmcp dev Command
    participant Watcher as File Watcher
    participant Server as minimax_mcp/server.py
    
    Dev->>Script: Execute ./scripts/dev.sh
    Script->>UV: uv run --extra dev
    UV->>UV: Load dev dependencies<br/>from pyproject.toml
    UV->>FastMCP: Launch fastmcp dev
    FastMCP->>Watcher: Start file monitoring<br/>watch minimax_mcp/**/*.py
    FastMCP->>Server: Initial server load
    Server-->>FastMCP: Server ready (stdio transport)
    FastMCP-->>Dev: Development server running
    
    Dev->>Server: Modify source file
    Watcher->>Watcher: Detect file change
    Watcher->>Server: Trigger reload
    Server->>Server: Re-import modules
    Server-->>Dev: Updated server ready
    
    Note over Dev,Server: Hot reload continues<br/>for all code changes
```

The `fastmcp dev` command provides automatic hot-reloading when source files change, eliminating the need to manually restart the server during development.

**Key Features:**
- **Hot Reload**: Automatically restarts server on file changes
- **stdio Transport**: Uses standard input/output for MCP protocol communication
- **Error Display**: Shows detailed error messages and stack traces in development mode

**Sources:** [scripts/dev.sh:1-2](), [pyproject.toml:37]()

---

## Testing

Testing documentation is available at [Testing](#6.3). The project uses `pytest` with coverage reporting:

### Test Configuration

```mermaid
graph LR
    subgraph "pytest Configuration"
        PyProjectToml["pyproject.toml<br/>[tool.pytest.ini_options]"]
        TestPaths["testpaths=['tests']"]
        PythonFiles["python_files=['test_*.py']"]
        Addopts["addopts='-v --cov=minimax_mcp<br/>--cov-report=term-missing'"]
    end
    
    subgraph "Test Execution"
        PytestCmd["pytest command"]
        TestDiscovery["Discover test_*.py<br/>in tests/ directory"]
        RunTests["Execute test functions"]
        Coverage["Generate coverage report"]
    end
    
    subgraph "Coverage Output"
        TermReport["Terminal report<br/>with missing lines"]
        CoverageXML["coverage.xml<br/>(optional)"]
        CoverageFile[".coverage file"]
    end
    
    PyProjectToml --> TestPaths
    PyProjectToml --> PythonFiles
    PyProjectToml --> Addopts
    
    TestPaths --> PytestCmd
    PythonFiles --> PytestCmd
    Addopts --> PytestCmd
    
    PytestCmd --> TestDiscovery
    TestDiscovery --> RunTests
    RunTests --> Coverage
    
    Coverage --> TermReport
    Coverage --> CoverageXML
    Coverage --> CoverageFile
    
    style PytestCmd fill:#e1f5ff
    style Coverage fill:#d4edda
```

**Configuration Details:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `testpaths` | `["tests"]` | Directory containing test files |
| `python_files` | `["test_*.py"]` | Test file naming pattern |
| `addopts` | `-v --cov=minimax_mcp --cov-report=term-missing` | Verbose output, coverage on `minimax_mcp` package, show missing lines |

**Sources:** [pyproject.toml:48-51](), [.gitignore:14-15]()

---

## Code Quality Tools

See [Code Quality Tools](#6.4) for comprehensive documentation. The project enforces code quality through:

### Ruff Linter and Formatter

`ruff` is a fast Python linter and formatter that replaces multiple tools (flake8, isort, black). It is configured in `pyproject.toml` and runs automatically via pre-commit hooks.

```mermaid
graph TB
    subgraph "Ruff Configuration"
        PyProject["pyproject.toml<br/>ruff>=0.3.0"]
        RuffConfig["Ruff config<br/>(if present in pyproject.toml)"]
    end
    
    subgraph "Pre-commit Integration"
        PreCommitConfig[".pre-commit-config.yaml<br/>(generated by setup)"]
        RuffHook["Ruff hook<br/>check & format"]
    end
    
    subgraph "Manual Execution"
        RuffCheck["ruff check .<br/>(find issues)"]
        RuffFormat["ruff format .<br/>(auto-fix formatting)"]
        RuffFix["ruff check --fix .<br/>(auto-fix issues)"]
    end
    
    subgraph "Git Workflow"
        GitAdd["git add files"]
        GitCommit["git commit"]
        PreCommitRun["pre-commit runs"]
        RuffExecute["Ruff checks code"]
        Result{Pass?}
        CommitSuccess["Commit created"]
        CommitFail["Commit blocked<br/>Fix issues"]
    end
    
    PyProject --> PreCommitConfig
    RuffConfig --> PreCommitConfig
    PreCommitConfig --> RuffHook
    
    PyProject --> RuffCheck
    PyProject --> RuffFormat
    PyProject --> RuffFix
    
    GitAdd --> GitCommit
    GitCommit --> PreCommitRun
    PreCommitRun --> RuffExecute
    RuffExecute --> Result
    Result -->|Yes| CommitSuccess
    Result -->|No| CommitFail
    CommitFail --> RuffFix
    
    style RuffExecute fill:#fff3cd
    style CommitSuccess fill:#d4edda
    style CommitFail fill:#f8d7da
```

**Sources:** [pyproject.toml:36]()

### Pre-commit Hooks

Pre-commit hooks automatically run quality checks before each commit. They are installed during environment setup and execute Ruff checks on staged files.

**Hook Execution Flow:**
1. Developer runs `git commit`
2. Pre-commit intercepts the commit
3. Ruff checks all staged Python files
4. If checks pass, commit proceeds
5. If checks fail, commit is blocked until issues are fixed

**Sources:** [pyproject.toml:35]()

---

## Building and Deployment

Full documentation at [Building and Deployment](#6.5). The project uses `uv build` for package creation and `twine` for PyPI uploads.

### Build Pipeline

```mermaid
flowchart TB
    subgraph "Build Process"
        BuildScript["scripts/build.sh"]
        UVBuild["uv build"]
        PyProjectMeta["Read metadata from<br/>pyproject.toml"]
        SourceDist["Create source distribution<br/>.tar.gz"]
        Wheel["Create wheel<br/>.whl"]
        DistDir["Output to dist/"]
    end
    
    subgraph "Deployment Process"
        DeployScript["scripts/deploy.sh"]
        TwineCheck["twine check dist/*"]
        UploadChoice{"Target?"}
        TestPyPI["twine upload<br/>--repository testpypi"]
        PyPI["twine upload<br/>--repository pypi"]
    end
    
    subgraph "Package Metadata"
        Name["name='minimax-coding-plan-mcp'"]
        Version["version='0.0.4'"]
        Description["description=..."]
        Authors["authors=[...]"]
        License["license={file='LICENSE'}"]
        Dependencies["dependencies=[...]"]
    end
    
    BuildScript --> UVBuild
    UVBuild --> PyProjectMeta
    PyProjectMeta --> Name
    PyProjectMeta --> Version
    PyProjectMeta --> Description
    PyProjectMeta --> Authors
    PyProjectMeta --> License
    PyProjectMeta --> Dependencies
    
    UVBuild --> SourceDist
    UVBuild --> Wheel
    SourceDist --> DistDir
    Wheel --> DistDir
    
    DistDir --> DeployScript
    DeployScript --> TwineCheck
    TwineCheck --> UploadChoice
    UploadChoice -->|Test| TestPyPI
    UploadChoice -->|Production| PyPI
    
    style UVBuild fill:#d4edda
    style TestPyPI fill:#fff3cd
    style PyPI fill:#f8d7da
```

**Package Artifacts:**
- **Source Distribution** (`minimax-coding-plan-mcp-0.0.4.tar.gz`): Contains all source code and metadata
- **Wheel** (`minimax_coding_plan_mcp-0.0.4-py3-none-any.whl`): Pre-built binary package for faster installation

**Deployment Targets:**
- **TestPyPI** (`--repository testpypi`): Test repository for validating packages before production release
- **PyPI** (`--repository pypi`): Production Python Package Index for public distribution

**Sources:** [pyproject.toml:1-16](), [pyproject.toml:44-46]()

---

## Key Development Files

```mermaid
graph TB
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>Project metadata & dependencies"]
        UVLock["uv.lock<br/>Locked dependency versions"]
        GitIgnore[".gitignore<br/>Excluded files"]
        EnvExample[".env.example<br/>Environment variable template"]
    end
    
    subgraph "Development Scripts"
        SetupSh["scripts/setup.sh<br/>Initial environment setup"]
        DevSh["scripts/dev.sh<br/>Run development server"]
        TestSh["scripts/test.sh<br/>Execute test suite"]
        BuildSh["scripts/build.sh<br/>Build distribution packages"]
        DeploySh["scripts/deploy.sh<br/>Upload to PyPI"]
    end
    
    subgraph "Source Code"
        ServerPy["minimax_mcp/server.py<br/>Main server implementation"]
        ClientPy["minimax_mcp/client.py<br/>API client"]
        UtilsPy["minimax_mcp/utils.py<br/>Image processing utilities"]
        ConstPy["minimax_mcp/const.py<br/>Constants"]
        InitPy["minimax_mcp/__init__.py<br/>Package initialization"]
        MainPy["minimax_mcp/__main__.py<br/>Config generator"]
    end
    
    subgraph "Generated Artifacts"
        VenvDir[".venv/<br/>Virtual environment"]
        DistDir["dist/<br/>Built packages"]
        CoverageDir[".coverage<br/>Coverage data"]
        BuildDir["build/<br/>Build artifacts"]
        EggInfo["*.egg-info/<br/>Package metadata"]
    end
    
    PyProject --> UVLock
    PyProject --> SetupSh
    PyProject --> DevSh
    PyProject --> BuildSh
    
    SetupSh --> VenvDir
    BuildSh --> DistDir
    TestSh --> CoverageDir
    BuildSh --> BuildDir
    BuildSh --> EggInfo
    
    DevSh --> ServerPy
    
    GitIgnore -.-> VenvDir
    GitIgnore -.-> DistDir
    GitIgnore -.-> CoverageDir
    GitIgnore -.-> BuildDir
    GitIgnore -.-> EggInfo
    
    style PyProject fill:#fff3cd
    style ServerPy fill:#e1f5ff
    style VenvDir fill:#e9ecef
```

**Ignored Patterns (from `.gitignore`):**
- Python bytecode: `*.pyc`, `*.pyo`, `*.pyd`
- Environment files: `.env`, `.venv`
- Build artifacts: `build/`, `dist/`, `*.egg-info/`
- Coverage reports: `.coverage`, `coverage.xml`
- IDE files: `.cursor`, `.cursorignore`

**Sources:** [.gitignore:1-15](), [pyproject.toml:1-52]()

---

## Summary

The development workflow for `minimax-coding-plan-mcp` follows modern Python best practices:

1. **Fast Setup**: `uv` provides rapid dependency installation
2. **Quality-First**: Pre-commit hooks and Ruff ensure consistent code quality
3. **Developer-Friendly**: Hot reload via `fastmcp dev` accelerates iteration
4. **Test Coverage**: Pytest with coverage reporting validates changes
5. **Simple Deployment**: Automated build and upload scripts streamline releases

For environment-specific setup details, see [Development Environment Setup](#6.1). For running the server in development, see [Running in Development Mode](#6.2). For testing strategies, see [Testing](#6.3).

**Sources:** [pyproject.toml:1-52](), [scripts/dev.sh:1-2](), [uv.lock:1-1000]()

---

