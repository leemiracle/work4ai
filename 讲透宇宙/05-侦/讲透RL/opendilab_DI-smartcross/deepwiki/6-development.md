<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 6 Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.style.yapf](.style.yapf)
- [LICENSE](LICENSE)
- [cloc.sh](cloc.sh)
- [format.sh](format.sh)
- [smartcross/envs/sumo_arterial_7roads/route/1100/2_eg.rou.xml](smartcross/envs/sumo_arterial_7roads/route/1100/2_eg.rou.xml)
- [smartcross/policy/__init__.py](smartcross/policy/__init__.py)

</details>



This page provides a comprehensive guide for developers working on the DI-smartcross codebase. It covers the project's development infrastructure, including testing frameworks, continuous integration/continuous deployment (CI/CD) pipelines, code quality standards, and contribution workflows. This information is essential for understanding how to maintain code quality, run tests, and contribute to the project effectively.

For information about the project structure and module organization, see [Project Structure](#6.1). For details on testing environments and policies, see [Testing](#6.2). For CI/CD workflows, see [CI/CD Pipeline](#6.3). For code formatting and style guidelines, see [Code Quality and Style](#6.4).

## Development Infrastructure Overview

The DI-smartcross project employs a comprehensive development infrastructure that ensures code quality, maintainability, and reliability through automated testing, style enforcement, and documentation generation.

```mermaid
graph TB
    subgraph "Developer Workflow"
        Dev["Developer"]
        LocalTest["Local Testing<br/>pytest"]
        LocalFormat["Local Formatting<br/>format.sh"]
        Commit["Git Commit"]
        Push["Git Push"]
    end
    
    subgraph "CI/CD Automation"
        TestWorkflow["test.yml<br/>Code Test Workflow"]
        StyleWorkflow["style.yml<br/>Style Workflow"]
        DocWorkflow["doc.yml<br/>Docs Deploy Workflow"]
    end
    
    subgraph "Quality Gates"
        Pytest["pytest execution<br/>envtest + policytest"]
        Flake8["flake8 linting"]
        YapfCheck["yapf format check"]
        ClocMetrics["cloc metrics"]
        Codecov["codecov upload"]
    end
    
    subgraph "Outputs"
        Badges["GitHub Gist Badges<br/>LOC + Comments"]
        GHPages["GitHub Pages<br/>Documentation"]
        Coverage["Coverage Reports"]
    end
    
    Dev --> LocalTest
    Dev --> LocalFormat
    LocalTest --> Commit
    LocalFormat --> Commit
    Commit --> Push
    
    Push --> TestWorkflow
    Push --> StyleWorkflow
    Push --> DocWorkflow
    
    TestWorkflow --> Pytest
    Pytest --> Codecov
    Codecov --> Coverage
    
    StyleWorkflow --> Flake8
    StyleWorkflow --> YapfCheck
    StyleWorkflow --> ClocMetrics
    ClocMetrics --> Badges
    
    DocWorkflow --> GHPages
```

**Development Infrastructure Components**

Sources: [.github/workflows/test.yml](), [.github/workflows/style.yml](), [.github/workflows/doc.yml](), [format.sh](), [cloc.sh]()

The development infrastructure consists of three primary automated workflows triggered on code changes, along with local development tools that developers use before committing code.

## Continuous Integration Workflows

The project uses GitHub Actions to automate testing, style checking, and documentation deployment. All workflows are located in [.github/workflows/]().

### Test Workflow

```mermaid
graph LR
    subgraph "test.yml Trigger"
        PushEvent["git push event"]
        SkipCheck["Check commit message<br/>for 'ci skip'"]
    end
    
    subgraph "Matrix Build"
        Py36["Python 3.6"]
        Py37["Python 3.7"]
        Py38["Python 3.8"]
    end
    
    subgraph "Setup Phase"
        InstallSUMO["Install SUMO<br/>from ppa:sumo/stable"]
        InstallCityFlow["Clone & Install<br/>CityFlow from source"]
        InstallPkg["pip install -e .<br/>pip install -e .[test]"]
        ModifyTraci["modify_traci_connect<br/>_timeout.sh"]
    end
    
    subgraph "Test Execution"
        EnvTest["pytest -sv -m envtest"]
        PolicyTest["pytest -sv -m policytest"]
    end
    
    subgraph "Reporting"
        CoverageUpload["codecov upload<br/>coverage.xml"]
    end
    
    PushEvent --> SkipCheck
    SkipCheck --> Py36
    SkipCheck --> Py37
    SkipCheck --> Py38
    
    Py36 --> InstallSUMO
    Py37 --> InstallSUMO
    Py38 --> InstallSUMO
    
    InstallSUMO --> InstallCityFlow
    InstallCityFlow --> InstallPkg
    InstallPkg --> ModifyTraci
    
    ModifyTraci --> EnvTest
    ModifyTraci --> PolicyTest
    
    EnvTest --> CoverageUpload
    PolicyTest --> CoverageUpload
```

**Test Workflow Details**

The test workflow defined in [.github/workflows/test.yml:1-62]() executes on every push event and performs the following:

| Stage | Actions | Configuration |
|-------|---------|---------------|
| **Trigger** | Push events | Skips if commit message contains `'ci skip'` |
| **Matrix** | Python 3.6, 3.7, 3.8 | Ubuntu latest runner |
| **SUMO Setup** | `sudo add-apt-repository ppa:sumo/stable`<br/>`sudo apt-get install sumo sumo-tools` | Sets `SUMO_HOME=/usr/share/sumo/tools` |
| **CityFlow Setup** | Clone from GitHub<br/>`python -m pip install -e .` | Builds from source |
| **Package Install** | `python -m pip install -e .`<br/>`python -m pip install -e ".[test]"` | Installs with test dependencies |
| **TraCI Patch** | `./modify_traci_connect_timeout.sh` | Increases timeout for CI environment |
| **Test Execution** | `pytest -sv -m envtest`<br/>`pytest -sv -m policytest` | Separate runs for environment and policy tests |
| **Coverage** | Upload to Codecov | Uses `CODECOV_TOKEN` secret |

The workflow uses pytest markers to categorize tests:
- `envtest`: Tests for SUMO and CityFlow environment implementations
- `policytest`: Tests for baseline and RL policy implementations

Sources: [.github/workflows/test.yml:1-62]()

### Style Workflow

```mermaid
graph TB
    subgraph "style.yml Triggers"
        Push["Push Event"]
        PR["Pull Request Event"]
    end
    
    subgraph "Code Style Checks"
        YapfFormat["yapf format check<br/>format.sh --test"]
        Flake8Lint["flake8 ./smartcross"]
    end
    
    subgraph "Code Metrics"
        ClocExec["cloc execution"]
        LOCCalc["Calculate LOC<br/>./cloc.sh --loc"]
        CommentCalc["Calculate Comments %<br/>./cloc.sh --percentage"]
    end
    
    subgraph "Badge Generation"
        LOCBadge["Lines of Code Badge<br/>dynamic-badges-action"]
        CommentBadge["Comments Badge<br/>dynamic-badges-action"]
        GistUpdate["Update GitHub Gist<br/>loc.json + comments.json"]
    end
    
    Push --> YapfFormat
    PR --> YapfFormat
    Push --> Flake8Lint
    PR --> Flake8Lint
    
    YapfFormat --> ClocExec
    Flake8Lint --> ClocExec
    
    ClocExec --> LOCCalc
    ClocExec --> CommentCalc
    
    LOCCalc --> LOCBadge
    CommentCalc --> CommentBadge
    
    LOCBadge --> GistUpdate
    CommentBadge --> GistUpdate
```

**Style Workflow Details**

The style workflow defined in [.github/workflows/style.yml:1-57]() enforces code quality standards:

**Code Style Verification:**
- Executes `format.sh ./smartcross --test` to verify yapf formatting ([.github/workflows/style.yml:28]())
- Runs `flake8 ./smartcross` to check for linting violations ([.github/workflows/style.yml:29]())
- Uses Python 3.7 as the standard version for style checks

**Code Metrics Collection:**
- Uses `cloc` (Count Lines Of Code) tool to analyze Python code ([.github/workflows/style.yml:36]())
- Calculates total lines of code via `./cloc.sh --loc` ([.github/workflows/style.yml:37]())
- Calculates comment percentage via `./cloc.sh --percentage` ([.github/workflows/style.yml:38]())

**Dynamic Badge Updates:**
- Updates "Lines of Code" badge in GitHub Gist ([.github/workflows/style.yml:39-47]())
- Updates "Comments" percentage badge ([.github/workflows/style.yml:48-56]())
- Requires `GIST_SECRET` and `BADGE_GIST_ID` secrets for authentication

Sources: [.github/workflows/style.yml:1-57](), [format.sh:1-21](), [cloc.sh:1-70]()

### Documentation Workflow

The documentation workflow in [.github/workflows/doc.yml:1-43]() automatically builds and deploys Sphinx documentation:

**Trigger Conditions:**
- Push to `main` branch
- Push to branches matching `doc/*` or `dev/*`
- Published releases

**Build Process:**
1. Installs system dependencies: `make`, `wget`, `curl`, `cloc`, `graphviz`, `pandoc`
2. Installs Python documentation dependencies: `pip install -e .[doc]`
3. Generates HTML documentation: `make -C ./docs html`
4. Deploys to `gh-pages` branch using `JamesIves/github-pages-deploy-action`

Sources: [.github/workflows/doc.yml:1-43]()

## Local Development Tools

### Code Formatting Script

```mermaid
graph LR
    subgraph "format.sh Script"
        Entry["format.sh TARGET"]
        VersionCheck["Check yapf version<br/>Require 0.29.0"]
        Format["yapf --in-place --recursive<br/>--style .style.yapf"]
        TestMode["--test flag check"]
        GitDiff["git diff --quiet"]
        Success["Exit 0"]
        Failure["Exit 1"]
    end
    
    Entry --> VersionCheck
    VersionCheck -->|"version != 0.29.0"| Failure
    VersionCheck -->|"version == 0.29.0"| Format
    Format --> TestMode
    TestMode -->|"no --test"| Success
    TestMode -->|"--test"| GitDiff
    GitDiff -->|"no changes"| Success
    GitDiff -->|"has changes"| Failure
```

**Formatting Tool Configuration**

The [format.sh:1-21]() script provides local code formatting:

**Usage:**
```bash
# Format code in-place
bash format.sh ./smartcross

# Check formatting (CI mode)
bash format.sh ./smartcross --test
```

**Requirements:**
- yapf version 0.29.0 exactly ([format.sh:5-9]())
- Configuration from [.style.yapf]() file

**Style Configuration ([.style.yapf:1-12]()):**

| Setting | Value | Description |
|---------|-------|-------------|
| `BASED_ON_STYLE` | `pep8` | Base style guideline |
| `COLUMN_LIMIT` | `120` | Maximum line length |
| `DEDENT_CLOSING_BRACKETS` | `True` | Closing bracket indentation |
| `SPLIT_BEFORE_FIRST_ARGUMENT` | `True` | Function argument formatting |
| `ALLOW_SPLIT_BEFORE_DICT_VALUE` | `False` | Dictionary value placement |
| `JOIN_MULTIPLE_LINES` | `False` | Preserve line breaks |
| `BLANK_LINE_BEFORE_NESTED_CLASS_OR_DEF` | `True` | Spacing for nested definitions |
| `BLANK_LINES_AROUND_TOP_LEVEL_DEFINITION` | `2` | Spacing between top-level items |
| `SPACES_AROUND_POWER_OPERATOR` | `True` | Spacing for `**` operator |

Sources: [format.sh:1-21](), [.style.yapf:1-12]()

### Code Metrics Script

The [cloc.sh:1-70]() script provides detailed code metrics:

**Script Functionality:**
1. Executes `cloc` on Python files in the repository ([cloc.sh:16]())
2. Parses markdown table output to extract metrics
3. Adjusts comment count to exclude copyright headers and separator comments ([cloc.sh:34-36]())

**Usage:**
```bash
# Show all metrics
./cloc.sh

# Show lines of code only
./cloc.sh --loc

# Show comment lines only
./cloc.sh --comments

# Show comment percentage only
./cloc.sh --percentage
```

**Metric Adjustments:**
- Subtracts 5-line copyright header per file
- Excludes separator comments (e.g., `//////`, `// ----------`)
- Provides conservative estimate of meaningful comments

Sources: [cloc.sh:1-70]()

## Version Control Configuration

### Git Ignore Patterns

The [.gitignore:1-143]() file specifies which files should not be tracked by version control:

**Python Artifacts:**
- `__pycache__/`, `*.py[cod]`, `*$py.class` - Bytecode files ([.gitignore:2-4]())
- `*.egg-info/`, `dist/`, `build/` - Package distribution files ([.gitignore:9-28]())

**Testing and Coverage:**
- `.pytest_cache/`, `.coverage`, `coverage.xml` - Test artifacts ([.gitignore:40-52]())
- `htmlcov/`, `.tox/` - Coverage reports ([.gitignore:41-42]())

**Documentation:**
- `docs/_build/` - Sphinx build output ([.gitignore:72]())

**Environment Files:**
- `.venv/`, `env/`, `venv/` - Virtual environments ([.gitignore:104-111]())

**SUMO-Specific Exclusions:**
```
*.out.xml               # SUMO output files
*eg.rou.xml            # Generated route files (except specific test files)
*_case_info.json       # Case information files
*_flow*.sumocfg        # Flow configuration files
```
([.gitignore:132-136]())

**IDE and Experiment Outputs:**
- `.vscode` - VSCode settings ([.gitignore:138]())
- `debug`, `exp*` - Debugging and experiment outputs ([.gitignore:139-140]())
- `replay*.json`, `replay*.txt` - Replay files ([.gitignore:141-142]())

Sources: [.gitignore:1-143]()

## Issue and Pull Request Templates

### Issue Template Structure

The project provides a structured issue template at [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md:1-23]():

**Required Information:**
- Issue categories (exception bug, RL algorithm bug, system bug, documentation, feature request)
- Confirmation of reviewing README and searching existing issues
- Version information: `smartcross.__version__`, `torch.__version__`, `sys.version`, `sys.platform`

### Pull Request Template

The PR template at [.github/pull_request_template.md:1-15]() requires:

**Pre-merge Checklist:**
- Merge latest source branch and resolve conflicts
- Pass style check (yapf + flake8)
- Pass all tests (pytest)

**Documentation:**
- Description of changes
- Related issue reference
- TODO items if applicable

Sources: [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md:1-23](), [.github/pull_request_template.md:1-15]()

## Development Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Local as Local Environment
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant Codecov as Codecov
    participant Gist as GitHub Gist
    participant Pages as GitHub Pages
    
    Dev->>Local: Write code
    Dev->>Local: Run pytest locally
    Dev->>Local: Run format.sh
    
    Dev->>Git: git commit
    Dev->>Git: git push
    
    Git->>GHA: Trigger workflows
    
    par Test Workflow (test.yml)
        GHA->>GHA: Setup Python 3.6, 3.7, 3.8
        GHA->>GHA: Install SUMO & CityFlow
        GHA->>GHA: pytest -m envtest
        GHA->>GHA: pytest -m policytest
        GHA->>Codecov: Upload coverage.xml
    end
    
    par Style Workflow (style.yml)
        GHA->>GHA: yapf format check
        GHA->>GHA: flake8 linting
        GHA->>GHA: cloc metrics
        GHA->>Gist: Update LOC badge
        GHA->>Gist: Update Comments badge
    end
    
    par Doc Workflow (doc.yml)
        GHA->>GHA: make -C ./docs html
        GHA->>Pages: Deploy to gh-pages
    end
    
    GHA-->>Dev: Workflow results
    Codecov-->>Dev: Coverage report
```

**Workflow Sequence**

This diagram illustrates the complete development cycle from code changes to automated quality assurance and deployment. Developers work locally, run tests and formatting, then push to the repository. GitHub Actions automatically executes parallel workflows for testing, style checking, and documentation deployment.

Sources: [.github/workflows/test.yml](), [.github/workflows/style.yml](), [.github/workflows/doc.yml]()

## Testing Infrastructure

The project uses pytest with custom markers to organize tests:

**Test Markers:**
- `envtest`: Environment tests for SUMO and CityFlow wrappers
- `policytest`: Policy implementation tests

**Test Execution in CI:**
```bash
export SUMO_HOME=/usr/share/sumo/tools
pytest -sv -m envtest
pytest -sv -m policytest
```

Tests are executed separately to provide clear failure isolation and faster debugging. The `-sv` flags enable verbose output with detailed test names and print statements.

**Required Environment:**
- SUMO installation with `SUMO_HOME` set
- CityFlow installed from source
- Modified TraCI timeout (via `modify_traci_connect_timeout.sh`)

For detailed information about test implementations, see [Testing](#6.2).

Sources: [.github/workflows/test.yml:49-53]()

## Licensing

The project is licensed under Apache License 2.0 as specified in [LICENSE:1-202](). This permissive open-source license allows:
- Commercial use
- Distribution
- Modification
- Patent use
- Private use

With conditions requiring:
- License and copyright notice
- State changes
- Disclaimer of warranty
- Limitation of liability

Sources: [LICENSE:1-202]()

---

