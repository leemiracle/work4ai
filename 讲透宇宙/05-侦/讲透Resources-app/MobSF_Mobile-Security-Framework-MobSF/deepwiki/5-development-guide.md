<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [.github/workflows/auto-comment.yml](.github/workflows/auto-comment.yml)
- [.github/workflows/mobsf-test.yml](.github/workflows/mobsf-test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [mobsf/signatures/exodus_trackers](mobsf/signatures/exodus_trackers)
- [mobsf/signatures/maltrail-malware-domains.txt](mobsf/signatures/maltrail-malware-domains.txt)
- [setup.bat](setup.bat)
- [setup.sh](setup.sh)
- [tox.ini](tox.ini)

</details>



This page is the entry point for contributors to MobSF. It covers the development environment setup, project layout, code quality standards, and the overall contribution workflow. Detailed sub-topics are covered in the following child pages:

| Page | Title | Contents |
|------|-------|----------|
| 5.1 | Contributing | Bug reporting, feature requests, PR process, Slack channel |
| 5.2 | CI/CD Pipeline | GitHub Actions workflows, Docker builds, PyPI publishing |
| 5.3 | Testing | Tox environments, end-to-end test suites, running tests locally |
| 5.4 | Tool Management | JADX, Frida server, upstream proxy, hash verification, `clean.sh` |

## Development Environment Overview

MobSF follows a standardized development workflow using Poetry for dependency management, Tox for testing automation, and GitHub Actions for continuous integration. The project supports Python 3.12 and 3.13 across Ubuntu, macOS, and Windows platforms.

### Development Workflow Architecture

```mermaid
flowchart TB
    Fork["Fork Repository<br/>github.com/MobSF/Mobile-Security-Framework-MobSF"]
    Clone["Clone Fork<br/>git clone"]
    Setup["Setup Environment<br/>poetry install"]
    
    subgraph "Local Development"
        Branch["Create Feature Branch<br/>git checkout -b feature/name"]
        Code["Write Code"]
        Lint["Run Linting<br/>tox -e lint"]
        Test["Run Tests<br/>tox -e test"]
        Commit["Commit Changes<br/>git commit"]
    end
    
    subgraph "Quality Gates"
        AutoPEP8["autopep8<br/>Auto-formatting"]
        Flake8["flake8<br/>Style Checking"]
        Codespell["codespell<br/>Spell Checking"]
        UnitTests["Unit Tests<br/>manage.py test mobsf"]
    end
    
    subgraph "CI/CD Pipeline"
        Push["Push to Fork<br/>git push origin"]
        PR["Open Pull Request"]
        GHActions["GitHub Actions<br/>mobsf-test.yml"]
        MultiOS["Multi-OS Testing<br/>Ubuntu/macOS/Windows"]
        MultiPy["Multi-Python Testing<br/>3.12/3.13"]
        Review["Code Review"]
    end
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    Code --> Lint
    Lint --> AutoPEP8
    AutoPEP8 --> Flake8
    Flake8 --> Codespell
    Codespell --> Test
    Test --> UnitTests
    UnitTests --> Commit
    Commit --> Code
    Commit --> Push
    Push --> PR
    PR --> GHActions
    GHActions --> MultiOS
    GHActions --> MultiPy
    MultiOS --> Review
    MultiPy --> Review
    
    style Lint fill:#f9f9f9
    style Test fill:#f9f9f9
    style GHActions fill:#f9f9f9
```

**Sources:** [.github/CONTRIBUTING.md:98-131](), [.github/workflows/mobsf-test.yml:1-87]()

### Directory Structure and Ignored Files

The development environment excludes specific directories and files from version control and Docker builds:

| Pattern Type | Files/Directories | Purpose |
|-------------|-------------------|---------|
| Python Build | `__pycache__/`, `*.pyc`, `*.egg-info/`, `build/`, `dist/` | Compiled Python and build artifacts |
| Virtual Environments | `.venv/`, `venv/`, `env/` | Python virtual environment directories |
| IDE | `.vscode/`, `.idea/`, `.DS_Store` | Editor-specific configuration |
| Testing | `.tox/`, `.coverage`, `htmlcov/` | Test framework and coverage artifacts |
| MobSF Runtime | `mobsf/uploads/`, `mobsf/downloads/`, `mobsf/debug.log`, `mobsf/db.sqlite3` | Runtime data and logs |
| Migration Files | `mobsf/StaticAnalyzer/migrations/` | Django migration files |
| Secrets | `mobsf/secret`, `mobsf/MobSF/windows_vm_priv_key.asc` | Sensitive configuration files |

**Sources:** [.gitignore:1-82](), [.dockerignore:1-29]()

## Code Quality Standards

MobSF enforces strict code quality standards through automated linting and formatting tools configured in `tox.ini`.

### Linting Configuration

```mermaid
flowchart LR
    subgraph "Tox Lint Environment"
        ToxLint["tox -e lint"]
    end
    
    subgraph "Formatting Stage"
        AutoPEP8["autopep8<br/>--recursive --in-place"]
    end
    
    subgraph "Style Checking Stage"
        Flake8["flake8<br/>Max Complexity: 42<br/>Max Line Length: 88"]
        
        subgraph "Flake8 Plugins"
            BrokenLine["flake8-broken-line"]
            Bugbear["flake8-bugbear"]
            Builtins["flake8-builtins"]
            Commas["flake8-commas"]
            Comprehensions["flake8-comprehensions"]
            Docstrings["flake8-docstrings"]
            ImportOrder["flake8-import-order"]
            Quotes["flake8-quotes"]
            Naming["pep8-naming"]
            Radon["radon<br/>Max CC: 10"]
        end
    end
    
    subgraph "Spell Checking Stage"
        Codespell["codespell<br/>Ignore Words List<br/>Skip Directories"]
    end
    
    ToxLint --> AutoPEP8
    AutoPEP8 --> Flake8
    Flake8 --> BrokenLine
    Flake8 --> Bugbear
    Flake8 --> Builtins
    Flake8 --> Commas
    Flake8 --> Comprehensions
    Flake8 --> Docstrings
    Flake8 --> ImportOrder
    Flake8 --> Quotes
    Flake8 --> Naming
    Flake8 --> Radon
    Flake8 --> Codespell
```

**Sources:** [tox.ini:17-43]()

### Flake8 Configuration Details

The flake8 configuration enforces PEP 8 compliance with specific exceptions:

**Excluded Directories:**
- `.tox`, `.git`, `__pycache__`
- `mobsf/uploads`, `mobsf/downloads`, `mobsf/static`, `mobsf/templates`
- `venv`, `.venv`, `build`
- `mobsf/DynamicAnalyzer/tools/adb/`
- `mobsf/StaticAnalyzer/migrations/`

**Ignored Error Codes:**
| Code | Description | Rationale |
|------|-------------|-----------|
| D100-D105, D107 | Missing docstrings | Technical documentation in separate wiki |
| D401 | First line should be imperative | Style preference |
| W503 | Line break before binary operator | Conflicts with PEP 8 update |
| Q003 | String quote consistency | Allow single quotes |
| SF01 | Self import check | Allow private member access |
| I100 | Import order | Use Python sort imports |
| R701 | Function complexity | To be addressed incrementally |
| C901 | Function complexity | Maximum set to 42 |
| N400 | ASCII art compatibility | Allow invalid escape sequences |
| W605 | Invalid escape sequences | For ASCII art support |

**Complexity Thresholds:**
- `max-complexity = 42` - Maximum cyclomatic complexity per function
- `radon_max_cc = 10` - Radon complexity threshold
- `max-line-length = 88` - Maximum characters per line (Black-compatible)

**Sources:** [tox.ini:62-104]()

### Codespell Configuration

Spell checking ignores specific technical terms and file patterns:

**Ignored Words:**
`doubleclick`, `dout`, `ne`, `upto`, `lief`, `afile`

**Skipped Paths:**
- `./mobsf/StaticAnalyzer/tools/*` - External tools
- `./mobsf/signatures/*` - Signature databases (e.g., [mobsf/signatures/maltrail-malware-domains.txt:1-14761915]())
- `./mobsf/StaticAnalyzer/views/android/rules/*` - SAST rule definitions
- `.*.map`, `*.js`, `*.svg` - Generated and frontend files
- `./build/*`, `./.tox/*`, `./venv/*`, `./.git/*` - Build and environment directories
- `./poetry.lock` - Dependency lock file

**Sources:** [tox.ini:41-42]()

## Testing Framework

MobSF uses Tox to manage test environments across multiple Python versions, with Django's test framework for unit and integration tests.

### Test Environment Architecture

```mermaid
flowchart TB
    subgraph "Tox Test Environments"
        ToxIni["tox.ini<br/>envlist: py312, py313"]
    end
    
    subgraph "Test Environment Setup"
        GitSubmodules["git submodule update<br/>--init --recursive"]
        PoetryInstall["poetry install<br/>--no-root --only main"]
    end
    
    subgraph "Test Execution"
        DjangoTest["poetry run python manage.py<br/>test mobsf"]
        
        subgraph "Test Modules"
            StaticTests["StaticAnalyzer/tests.py<br/>Android/iOS/Windows Tests"]
            APITests["REST API Tests<br/>Upload/Scan/Report"]
            DynamicTests["DynamicAnalyzer Tests<br/>Instrumentation/Proxy"]
        end
    end
    
    subgraph "Test Artifacts"
        Coverage["Coverage Reports<br/>.coverage"]
        TestDB["Test Database<br/>test_db.sqlite3"]
        Logs["Test Logs<br/>debug.log"]
    end
    
    ToxIni --> GitSubmodules
    GitSubmodules --> PoetryInstall
    PoetryInstall --> DjangoTest
    DjangoTest --> StaticTests
    DjangoTest --> APITests
    DjangoTest --> DynamicTests
    StaticTests --> Coverage
    APITests --> Coverage
    DynamicTests --> Coverage
    DjangoTest --> TestDB
    DjangoTest --> Logs
```

**Sources:** [tox.ini:1-15](), [.github/workflows/mobsf-test.yml:75-79]()

### Test Execution Commands

| Command | Purpose | Python Versions |
|---------|---------|----------------|
| `tox -e test` | Run full test suite | py312, py313 |
| `tox -e lint` | Run linting checks | N/A |
| `tox -e clean` | Clean build artifacts | N/A |
| `poetry run python manage.py test mobsf` | Run tests directly | Current Python |
| `poetry run python manage.py test mobsf.StaticAnalyzer` | Run static analysis tests only | Current Python |

**Sources:** [tox.ini:6-15]()

## CI/CD Pipeline

The continuous integration pipeline executes on GitHub Actions across multiple platforms and Python versions.

### GitHub Actions Workflow Structure

```mermaid
flowchart TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request to master"]
    end
    
    subgraph "Build Matrix"
        Matrix["Strategy Matrix<br/>fail-fast: false"]
        
        subgraph "Operating Systems"
            Ubuntu["ubuntu-22.04"]
            MacOS["macos-latest"]
            Windows["windows-latest"]
        end
        
        subgraph "Python Versions"
            Py312["Python 3.12"]
            Py313["Python 3.13"]
        end
    end
    
    subgraph "Setup Steps"
        Checkout["actions/checkout@v3"]
        SetupPython["actions/setup-python@v3"]
        SetupTools["pip install pip poetry==1.8.4<br/>setuptools tox"]
    end
    
    subgraph "Platform-Specific Dependencies"
        UbuntuDeps["Ubuntu:<br/>wkhtmltopdf 0.12.6.1-2"]
        MacDeps["macOS:<br/>wkhtmltopdf 0.12.6-2"]
        WinDeps["Windows:<br/>choco install wkhtmltopdf"]
    end
    
    subgraph "Lint Stage"
        LintCheck["tox -e lint<br/>Ubuntu only"]
    end
    
    subgraph "Database Setup"
        Makemigrations["python manage.py<br/>makemigrations"]
        MakemigrationsStatic["makemigrations StaticAnalyzer"]
        Migrate["python manage.py migrate"]
        CreateRoles["python manage.py create_roles"]
    end
    
    subgraph "Test Execution"
        SetupJava["Setup Java 21 Temurin"]
        JavaVersion["java -version"]
        GitSubmodules["git submodule update"]
        RunTests["poetry run python<br/>manage.py test mobsf"]
    end
    
    subgraph "Package Test"
        BuildPackage["poetry build"]
        InstallWhl["pip install dist/*.whl"]
        MobsfDB["mobsf db"]
    end
    
    PushMaster --> Matrix
    PullRequest --> Matrix
    Matrix --> Ubuntu
    Matrix --> MacOS
    Matrix --> Windows
    Matrix --> Py312
    Matrix --> Py313
    
    Ubuntu --> Checkout
    MacOS --> Checkout
    Windows --> Checkout
    
    Checkout --> SetupPython
    SetupPython --> SetupTools
    SetupTools --> LintCheck
    SetupTools --> UbuntuDeps
    SetupTools --> MacDeps
    SetupTools --> WinDeps
    
    LintCheck --> Makemigrations
    UbuntuDeps --> Makemigrations
    MacDeps --> Makemigrations
    WinDeps --> Makemigrations
    
    Makemigrations --> MakemigrationsStatic
    MakemigrationsStatic --> Migrate
    Migrate --> CreateRoles
    CreateRoles --> SetupJava
    SetupJava --> JavaVersion
    JavaVersion --> GitSubmodules
    GitSubmodules --> RunTests
    RunTests --> BuildPackage
    BuildPackage --> InstallWhl
    InstallWhl --> MobsfDB
```

**Sources:** [.github/workflows/mobsf-test.yml:1-87]()

### CI/CD Environment Configuration

The workflow sets the following environment variable:

```python
MOBSF_DISABLE_AUTHENTICATION: "1"
```

This disables authentication requirements during testing to allow automated test execution without manual login.

**Platform-Specific Dependencies:**

| Platform | Dependency | Installation Method | Version |
|----------|-----------|---------------------|---------|
| Ubuntu 22.04 | xfonts-75dpi, xfonts-base, libssl3 | apt | Latest |
| Ubuntu 22.04 | wkhtmltopdf | wget + dpkg | 0.12.6.1-2.jammy |
| macOS | wkhtmltopdf | curl + installer | 0.12.6-2.macos-cocoa |
| Windows | wkhtmltopdf | chocolatey | Latest |
| All | Java Temurin | actions/setup-java@v4 | 21 |
| All | Poetry | pip | 1.8.4 |

**Sources:** [.github/workflows/mobsf-test.yml:9-58]()

### Test Execution Matrix

The pipeline creates a test matrix with 6 combinations:

| OS | Python 3.12 | Python 3.13 |
|----|------------|------------|
| Ubuntu 22.04 | ✓ | ✓ |
| macOS Latest | ✓ | ✓ |
| Windows Latest | ✓ | ✓ |

Each combination executes:
1. Linting (Ubuntu only)
2. Dependency installation via Poetry
3. Database migrations
4. Role creation
5. Unit tests
6. Package build and installation test (Unix only)

**Sources:** [.github/workflows/mobsf-test.yml:14-87]()

## Maintenance Utilities

MobSF provides utilities for cleaning build artifacts and maintaining a development environment.

### Cleanup Operations

```mermaid
flowchart LR
    subgraph "Tox Clean Environment"
        ToxClean["tox -e clean"]
    end
    
    subgraph "Python Artifact Cleanup"
        PyCache["find . -name '*.py[co]'<br/>-delete"]
        PyCacheDir["find . -name '__pycache__'<br/>-exec rm -fr"]
        EggInfo["find . -name '*.egg-info'<br/>-exec rm -fr"]
    end
    
    subgraph "Build Directory Cleanup"
        BuildDist["rm -rf build dist"]
    end
    
    subgraph "MobSF-Specific Cleanup"
        CleanScript["./scripts/clean.sh y"]
    end
    
    ToxClean --> PyCache
    ToxClean --> PyCacheDir
    ToxClean --> EggInfo
    ToxClean --> BuildDist
    ToxClean --> CleanScript
```

**Sources:** [tox.ini:44-56]()

### Cleanup Commands

The `tox -e clean` environment executes the following operations:

1. **Python Bytecode Removal:**
   - Deletes `*.pyc` and `*.pyo` compiled Python files
   - Removes all `__pycache__` directories

2. **Package Metadata Removal:**
   - Deletes all `*.egg-info` directories
   - Removes `build/` and `dist/` directories

3. **MobSF-Specific Cleanup:**
   - Executes `./scripts/clean.sh y` for application-specific cleanup

**Allowed External Commands:**
- `bash` - Shell script execution
- `find` - File system search
- `rm` - File removal

**Sources:** [tox.ini:44-56]()

## Issue Tracking and Support

MobSF uses GitHub Issues exclusively for bug reports and feature requests. Support questions should be directed to the Slack channel.

### Bug Report Requirements

Bug reports must include the following information:

| Field | Description | Required |
|-------|-------------|----------|
| Environment | OS, Python version, MobSF version | Yes |
| Explanation | What happens, under what conditions, expected behavior | Yes |
| Steps to Reproduce | Numbered list of reproduction steps | Yes |
| Log File | Contents of `~/.MobSF/debug.log` | Yes |
| Timely Response | Additional information when requested (25-day window) | Yes |

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:16-55]()

### Issue Template Structure

```mermaid
flowchart TB
    subgraph "Issue Submission"
        Template["Bug Report Template"]
    end
    
    subgraph "Required Sections"
        Environment["ENVIRONMENT<br/>OS/Python/MobSF Version"]
        Explanation["EXPLANATION<br/>What/When/Expected"]
        Steps["STEPS TO REPRODUCE<br/>Numbered List"]
        LogFile["LOG FILE<br/>~/.MobSF/debug.log"]
    end
    
    subgraph "Review Process"
        Initial["Initial Review"]
        RequestInfo["Request Additional Info"]
        Timeout["25-Day Response Window"]
        Close["Close Without Response"]
    end
    
    Template --> Environment
    Template --> Explanation
    Template --> Steps
    Template --> LogFile
    
    Environment --> Initial
    Explanation --> Initial
    Steps --> Initial
    LogFile --> Initial
    
    Initial --> RequestInfo
    RequestInfo --> Timeout
    Timeout --> Close
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-56](), [.github/CONTRIBUTING.md:42-44]()

### Automated Issue Management

GitHub Actions automatically comments on new issues and pull requests:

**Issue Opened Auto-Comment:**
```
👋 @{{ author }}

Issues is only for reporting a bug/feature request. For limited support, questions, and discussions, please join MobSF Slack channel

Please include all the requested and relevant information when opening a bug report. Improper reports will be closed without any response.
```

**Pull Request Opened Auto-Comment:**
```
👋 @{{ author }}

Thank you for sending this pull request ❤️.

Please make sure you have followed our contribution guidelines. We will review it as soon as possible
```

**Sources:** [.github/workflows/auto-comment.yml:1-25]()

## Contribution Workflow

Contributors must follow a structured workflow to ensure code quality and compatibility.

### Pull Request Process

```mermaid
flowchart TB
    subgraph "Repository Setup"
        Fork["Fork MobSF Repository"]
        Clone["git clone<br/>https://github.com/YOUR_USERNAME/Mobile-Security-Framework-MobSF.git"]
        Remote["git remote add upstream<br/>https://github.com/MobSF/Mobile-Security-Framework-MobSF.git"]
    end
    
    subgraph "Development Cycle"
        Sync["git checkout master<br/>git pull upstream master"]
        Branch["git checkout -b feature/name"]
        Code["Write Code<br/>Follow PEP 8"]
        Commit["git commit<br/>Follow Commit Guidelines"]
    end
    
    subgraph "Quality Assurance"
        LocalLint["tox -e lint"]
        LocalTest["tox -e test"]
    end
    
    subgraph "Pull Request Submission"
        Push["git push origin feature/name"]
        OpenPR["Open Pull Request<br/>Clear Title & Description"]
        CIChecks["GitHub Actions CI/CD"]
        CodeReview["Code Review by Maintainers"]
    end
    
    subgraph "Merge Decision"
        Approved["Approved"]
        ChangesRequested["Changes Requested"]
        Merged["Merged to master"]
    end
    
    Fork --> Clone
    Clone --> Remote
    Remote --> Sync
    Sync --> Branch
    Branch --> Code
    Code --> Commit
    Commit --> LocalLint
    LocalLint --> LocalTest
    LocalTest --> Push
    Push --> OpenPR
    OpenPR --> CIChecks
    CIChecks --> CodeReview
    CodeReview --> Approved
    CodeReview --> ChangesRequested
    ChangesRequested --> Code
    Approved --> Merged
```

**Sources:** [.github/CONTRIBUTING.md:98-131]()

### Commit Message Guidelines

Commits should follow these guidelines:

1. **Logical Chunks:** Commit changes in logical, self-contained units
2. **Message Format:** Follow [Tim Pope's guidelines](http://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html):
   - First line: 50 characters or less, imperative mood
   - Blank line
   - Detailed explanation wrapped at 72 characters
3. **Interactive Rebase:** Use `git rebase -i` to clean up commits before pushing

**Sources:** [.github/CONTRIBUTING.md:120-124]()

### Code Conventions

Contributors must adhere to:

- **Indentation:** Consistent with existing code (4 spaces for Python)
- **Comments:** Accurate and descriptive, explaining "why" not "what"
- **Style:** PEP 8 compliance enforced by flake8
- **Complexity:** Maximum cyclomatic complexity of 42
- **Line Length:** Maximum 88 characters
- **Testing:** Maintain or improve test coverage

**Sources:** [.github/CONTRIBUTING.md:95-96](), [tox.ini:102-104]()

### Communication Channels

| Channel | Purpose | URL |
|---------|---------|-----|
| GitHub Issues | Bug reports, feature requests | Repository issues tab |
| MobSF Slack | Support, questions, discussions | [Join Slack](https://join.slack.com/t/mobsf/shared_invite/zt-3ephptj6c-OuDMatJ9z9MT0T_Vb~l2pg) |
| Stack Overflow | Technical questions | Tag: `mobsf` |

**Important:** Do not use GitHub Issues for personal support requests. Issues used for support will be closed without response.

**Sources:** [.github/CONTRIBUTING.md:18-19](), [.github/SUPPORT.md:1-2](), [.github/workflows/auto-comment.yml:12-17]()

## Signature Database Maintenance

MobSF maintains several signature databases that require periodic updates:

### Malware Domain Signatures

The malware domain list is sourced from the Maltrail project and stored at `mobsf/signatures/maltrail-malware-domains.txt`. This file contains thousands of known malicious domains used for malware communication, phishing, and tracking.

**Example entries:**
```
wjcqsstycdujc.eu
ww1-filecloud.com
query.network
track.amishbrand.com
```

The database includes:
- Malware C&C domains
- Phishing domains
- Tracking domains
- Ad fraud domains
- Cryptojacking domains

**Sources:** [mobsf/signatures/maltrail-malware-domains.txt:1-100]()

### Tracker Signatures

The Exodus tracker database is maintained at `mobsf/signatures/exodus_trackers` and contains detailed information about mobile tracking libraries including:

- Tracker ID and name
- Code signatures (package names)
- Network signatures (domains)
- Privacy policy details
- Data collection methods
- Relationships with data brokers

**Example tracker entry structure:**
```json
{
  "id": 1,
  "name": "Tracker Name",
  "code_signature": "com.example.tracker.",
  "network_signature": "tracker\\.example\\.com",
  "website": "https://example.com",
  "categories": ["Analytics"]
}
```

**Sources:** [mobsf/signatures/exodus_trackers:1-100]()

For detailed tool management and signature update procedures, see [Tool Management](#5.4).

---

