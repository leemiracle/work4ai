<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/embark · page 7 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.jshintrc](.jshintrc)
- [dev-tools/check_project.sh](dev-tools/check_project.sh)
- [dev-tools/clean-setup.sh](dev-tools/clean-setup.sh)
- [dev-tools/test.sh](dev-tools/test.sh)
- [embark/embark/test_logreader.py](embark/embark/test_logreader.py)
- [embark/porter/tests.py](embark/porter/tests.py)
- [export-DB.sh](export-DB.sh)
- [helper/wickStrictModeFail.sh](helper/wickStrictModeFail.sh)
- [import-DB.sh](import-DB.sh)
- [supervisor.sh](supervisor.sh)
- [test/logreader/fail-log](test/logreader/fail-log)
- [test/logreader/good-log](test/logreader/good-log)

</details>



This page covers the development tools, processes, and workflows used for building and maintaining EMBArk. It provides an overview of the code quality assurance system, testing infrastructure, and development environment setup that enables collaborative development of the EMBArk firmware security scanning platform.

For detailed information about setting up the development environment and project maintenance, see [Development Environment](#7.1). For comprehensive testing procedures and framework details, see [Testing Framework](#7.2). For continuous integration and deployment processes, see [CI/CD Pipeline](#7.3).

## Development Workflow Overview

EMBArk follows a comprehensive development workflow that emphasizes code quality, automated testing, and consistent development practices across multiple programming languages and frameworks.

```mermaid
graph TD
    subgraph "Development Phase"
        Code["Code Changes<br/>Python, JavaScript, Shell, HTML"]
        Commit["Git Commit"]
    end
    
    subgraph "Quality Assurance"
        CheckScript["check_project.sh<br/>Multi-language Linting"]
        PyLint["pylint<br/>Python Code Analysis"]
        JSHint["jshint<br/>JavaScript Validation"]
        ShellCheck["shellcheck<br/>Shell Script Analysis"]
        DjLint["djlint<br/>Django Template Validation"]
        Bandit["bandit<br/>Security Analysis"]
    end
    
    subgraph "Testing Phase"
        UnitTests["Django Unit Tests<br/>test_logreader.py"]
        IntegrationTests["Integration Tests<br/>Porter, Analysis"]
        TestScript["test.sh<br/>Automated Test Runner"]
    end
    
    subgraph "Validation"
        DjangoCheck["Django Configuration<br/>manage.py check"]
        DockerValidation["Docker Compose<br/>Configuration Validation"]
        OpenAPIValidation["OpenAPI Spec<br/>Validation"]
    end
    
    Code --> Commit
    Commit --> CheckScript
    CheckScript --> PyLint
    CheckScript --> JSHint  
    CheckScript --> ShellCheck
    CheckScript --> DjLint
    CheckScript --> Bandit
    CheckScript --> DjangoCheck
    CheckScript --> DockerValidation
    CheckScript --> OpenAPIValidation
    
    PyLint --> UnitTests
    JSHint --> UnitTests
    UnitTests --> TestScript
    TestScript --> IntegrationTests
```

Sources: [dev-tools/check_project.sh:1-449](), [dev-tools/test.sh:1-73]()

## Code Quality Assurance System

The project employs a comprehensive multi-language code quality system through the `check_project.sh` script, which orchestrates various linting tools and validation processes.

### Language-Specific Quality Tools

| Language/Technology | Tool | Configuration | Purpose |
|-------------------|------|--------------|---------|
| Python | `pylint` | `.pylintrc` | Code style, error detection, Django integration |
| JavaScript | `jshint` | `.jshintrc` | Syntax validation, best practices |
| Shell Scripts | `shellcheck` | Built-in rules | Script correctness, security |
| HTML Templates | `djlint` | Default config | Django template validation |
| Python Security | `bandit` | `.banditrc` | Security vulnerability detection |
| Python Style | `pycodestyle` | `.pycodestylerc` | PEP 8 compliance |
| YAML Files | `yamllint` | Default config | YAML syntax validation |
| Docker | `docker compose` | Built-in validation | Container configuration |

Sources: [dev-tools/check_project.sh:62-73](), [.jshintrc:1-96]()

### Quality Check Process

The `check_project.sh` script implements an intelligent caching system for efficient development workflows:

```mermaid
graph LR
    subgraph "File Change Detection"
        FileModTime["File Modification Time<br/>stat -c %Y"]
        Cache["LAST_CHECKED_CACHE<br/>Cached Timestamps"]
        HasChanged["hasChanged()<br/>Comparison Logic"]
    end
    
    subgraph "Selective Processing"
        ChangedFiles["Changed Files Only<br/>--fast mode"]
        AllFiles["All Files<br/>Default mode"]
        SkipProcessing["Skip Unchanged<br/>Performance Optimization"]
    end
    
    subgraph "Quality Gates"
        LintPasses["All Lints Pass<br/>Rating 10/10"]
        ErrorFound["Errors Detected<br/>MODULES_TO_CHECK"]
        ExitSuccess["Exit 0<br/>Success"]
        ExitFailure["Exit 1<br/>Fix Required"]
    end
    
    FileModTime --> HasChanged
    Cache --> HasChanged
    HasChanged --> ChangedFiles
    HasChanged --> SkipProcessing
    ChangedFiles --> LintPasses
    AllFiles --> LintPasses
    LintPasses --> ExitSuccess
    LintPasses --> ErrorFound
    ErrorFound --> ExitFailure
```

Sources: [dev-tools/check_project.sh:49-58](), [dev-tools/check_project.sh:425-433]()

## Testing Infrastructure

EMBArk implements a multi-layered testing approach covering unit tests, integration tests, and functional validation.

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Django Testing Framework"
        TestCase["django.test.TestCase<br/>Base Test Class"]
        TestDatabase["Test Database<br/>Isolated Environment"]
        Fixtures["Test Fixtures<br/>FirmwareAnalysis Models"]
    end
    
    subgraph "Log Reader Testing"
        LogReaderTest["TestLogreader<br/>test_logreader.py"]
        GoodLog["good-log<br/>Valid EMBA Output"]
        BadLog["fail-log<br/>Error Conditions"]
        PhaseValidation["Phase Progress<br/>Percentage Calculation"]
    end
    
    subgraph "Porter Testing"
        PorterTest["TestImport<br/>tests.py (disabled)"]
        ZipImport["LogZipFile Import<br/>result_read_in()"]
        CSVProcessing["CSV Data Processing<br/>f50_base_aggregator.csv"]
    end
    
    subgraph "Test Automation"
        TestScript["test.sh<br/>Environment Setup"]
        TestHelpers["helper_embark_*.sh<br/>Utility Functions"]
        DockerCleanup["Container Management<br/>Cleanup Scripts"]
    end
    
    TestCase --> LogReaderTest
    TestCase --> PorterTest
    TestDatabase --> Fixtures
    Fixtures --> LogReaderTest
    
    LogReaderTest --> GoodLog
    LogReaderTest --> BadLog
    LogReaderTest --> PhaseValidation
    
    PorterTest --> ZipImport
    PorterTest --> CSVProcessing
    
    TestScript --> TestHelpers
    TestScript --> DockerCleanup
```

Sources: [embark/embark/test_logreader.py:34-131](), [embark/porter/tests.py:1-74](), [dev-tools/test.sh:1-73]()

### EMBA Log Reader Testing

The `TestLogreader` class validates the core log processing functionality that tracks EMBA analysis progress:

**Phase Validation Logic:**
- Pre-checking Phase (`EMBA_P_PHASE`): 0-25% progress
- Testing Phase (`EMBA_S_PHASE`): 25-50% progress  
- Live Analysis (`EMBA_L_PHASE`): 50-75% progress
- Final Analysis (`EMBA_F_PHASE`): 75-100% progress

**Test Process:**
1. Creates isolated `FirmwareAnalysis` instance with UUID
2. Simulates EMBA log output line-by-line
3. Validates percentage calculations using `logreader_status_calc()`
4. Verifies file integrity through `filecmp.cmp()`

Sources: [embark/embark/test_logreader.py:65-118]()

## Development Environment Management

The development workflow integrates Docker containerization with Python virtual environments for consistent development experiences.

### Container and Environment Setup

```mermaid
graph TD
    subgraph "Environment Variables"
        DjangoSettings["DJANGO_SETTINGS_MODULE<br/>embark.settings.dev"]
        PythonPath["PYTHONPATH<br/>embark/ directories"]
        PipenvVenv["PIPENV_VENV_IN_PROJECT<br/>Local .venv"]
        EmbarkDebug["EMBARK_DEBUG<br/>Development Mode"]
    end
    
    subgraph "Docker Services"
        MySQLContainer["embark_db<br/>MySQL 8.0 Container"]
        RedisContainer["embark_redis<br/>Redis 5 Container"]
        NetworkBackend["embark_backend<br/>Docker Network"]
        NetworkFrontend["embark_frontend<br/>Docker Network"]
    end
    
    subgraph "Development Scripts"
        TestScript["test.sh<br/>Test Environment"]
        CleanScript["clean-setup.sh<br/>Environment Reset"]
        CheckScript["check_project.sh<br/>Quality Assurance"]
    end
    
    subgraph "Cleanup Operations"
        ContainerStop["Container Shutdown<br/>docker container stop"]
        NetworkRemoval["Network Cleanup<br/>docker network rm"]
        MigrationClean["Migration Reset<br/>find . -path '*/migrations/*.py'"]
        ProcessKill["Port Cleanup<br/>fuser -k 8001/tcp"]
    end
    
    DjangoSettings --> TestScript
    PythonPath --> TestScript
    PipenvVenv --> TestScript
    EmbarkDebug --> TestScript
    
    TestScript --> MySQLContainer
    TestScript --> RedisContainer
    
    CleanScript --> ContainerStop
    CleanScript --> NetworkRemoval
    CleanScript --> MigrationClean
    CleanScript --> ProcessKill
    
    CheckScript --> DjangoSettings
```

Sources: [dev-tools/test.sh:23-26](), [dev-tools/clean-setup.sh:14-87](), [dev-tools/check_project.sh:18-20]()

### Development Utilities

**Project Maintenance Scripts:**
- `clean-setup.sh`: Complete environment reset, removes Docker containers, networks, and migrations
- `test.sh`: Automated test environment setup with helper function imports
- `check_project.sh`: Comprehensive code quality validation with caching support

**Git Integration:**
- `.gitignore` excludes development artifacts: `.venv/`, `__pycache__/`, `emba_logs/`, `.last_checked`
- Migration files are ignored except `__init__.py` to prevent development database conflicts
- Docker volumes and temporary files are excluded from version control

Sources: [.gitignore:1-38](), [dev-tools/clean-setup.sh:72-86](), [dev-tools/test.sh:43-58]()

## Development Tool Integration

EMBArk integrates multiple development tools through configuration files and automated scripts to maintain consistent code quality across the entire codebase.

### Linter Exception Tracking

The quality assurance system includes exception tracking to monitor and manage necessary linter bypasses:

```mermaid
graph LR
    subgraph "Exception Detection"
        SearchPatterns["Search Patterns<br/>jshint ignore, pylint: disable"]
        FileTypes["Target Extensions<br/>.js, .py, .html, .sh"]
        FindCommand["find with grep<br/>Pattern Matching"]
    end
    
    subgraph "Tool-Specific Exceptions"
        JSHintExceptions["jshint ignore<br/>JavaScript bypasses"]
        PylintExceptions["pylint: disable<br/>Python rule bypasses"]
        ShellCheckExceptions["shellcheck disable<br/>Shell script bypasses"]
        BanditExceptions["nosec<br/>Security scan bypasses"]
        DjLintExceptions["djlint<br/>Template bypasses"]
    end
    
    subgraph "Exception Management"
        ExceptionArray["EXCEPTIONS_TO_CHECK_ARR<br/>Tracked Exceptions"]
        ReviewPrompt["Manual Review<br/>Developer Attention"]
        DocumentExceptions["Exception Documentation<br/>Justification Required"]
    end
    
    SearchPatterns --> FindCommand
    FileTypes --> FindCommand
    FindCommand --> JSHintExceptions
    FindCommand --> PylintExceptions
    FindCommand --> ShellCheckExceptions
    FindCommand --> BanditExceptions
    FindCommand --> DjLintExceptions
    
    JSHintExceptions --> ExceptionArray
    PylintExceptions --> ExceptionArray
    ShellCheckExceptions --> ExceptionArray
    BanditExceptions --> ExceptionArray
    DjLintExceptions --> ExceptionArray
    
    ExceptionArray --> ReviewPrompt
    ReviewPrompt --> DocumentExceptions
```

Sources: [dev-tools/check_project.sh:332-377](), [dev-tools/check_project.sh:408-424]()

---

