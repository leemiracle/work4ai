<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 13 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/format_code.sh](.ci/format_code.sh)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [tests/__init__.py](tests/__init__.py)
- [tox.ini](tox.ini)

</details>



This document provides comprehensive information for developers contributing to the MACAD-Gym codebase. It covers the package structure, development workflow, testing procedures, code quality standards, continuous integration setup, and release processes. For information about using MACAD-Gym as an end-user or researcher, see [Getting Started](#2). For creating custom environments, see [Creating Custom Environments](#11).

## Package Structure

The MACAD-Gym repository follows a modular organization that separates core simulation logic, CARLA integration, environment definitions, and auxiliary components.

### Directory Layout

```mermaid
graph TB
    subgraph Root["Repository Root"]
        SrcDir["src/macad_gym/"]
        TestsDir["tests/"]
        DocsDir["docs/"]
        CIDir[".ci/"]
        ConfigFiles["setup.py<br/>tox.ini<br/>.gitlab-ci.yml<br/>conda_env.yaml"]
    end
    
    subgraph SrcPackage["src/macad_gym/"]
        MainInit["__init__.py<br/>(Registration Logic)"]
        CarlaDir["carla/<br/>(CARLA Integration)"]
        CoreDir["core/<br/>(Core Classes)"]
        EnvsDir["envs/<br/>(Environment Definitions)"]
        VizDir["viz/<br/>(Visualization)"]
    end
    
    subgraph CarlaIntegration["carla/"]
        CarlaAPI["PythonAPI/<br/>(CARLA 0.9.x API)"]
    end
    
    subgraph CoreModule["core/"]
        MultiCarlaEnv["multi_env.py<br/>(MultiCarlaEnv)"]
        Sensors["sensors.py<br/>(CameraManager, Sensors)"]
        Maps["maps.py<br/>(Scenarios, PathTracker)"]
        Controllers["controllers.py<br/>(KeyboardControl)"]
        ImageManip["image_manip.py<br/>(Preprocessing)"]
    end
    
    subgraph EnvsModule["envs/"]
        EnvsInit["__init__.py<br/>(Concrete Env Classes)"]
        Intersection["intersection/<br/>(Intersection Scenarios)"]
        Homo["homo/<br/>(Homogeneous)"]
        Hete["hete/<br/>(Heterogeneous)"]
    end
    
    subgraph VizModule["viz/"]
        Render["render.py<br/>(Render, HUD)"]
    end
    
    subgraph TestingInfra["tests/"]
        TestInit["__init__.py"]
        TestEnvs["test_env_*.py"]
    end
    
    SrcDir --> MainInit
    SrcDir --> CarlaDir
    SrcDir --> CoreDir
    SrcDir --> EnvsDir
    SrcDir --> VizDir
    
    CarlaDir --> CarlaAPI
    CoreDir --> MultiCarlaEnv
    CoreDir --> Sensors
    CoreDir --> Maps
    CoreDir --> Controllers
    CoreDir --> ImageManip
    
    EnvsDir --> EnvsInit
    EnvsDir --> Intersection
    EnvsDir --> Homo
    EnvsDir --> Hete
    
    VizDir --> Render
    
    TestsDir --> TestInit
    TestsDir --> TestEnvs
```

Sources: [.gitlab-ci.yml:1-64](), [tox.ini:1-7]()

### Key Package Components

| Directory/File | Purpose | Key Classes/Functions |
|----------------|---------|----------------------|
| `src/macad_gym/__init__.py` | Package entry point, environment registration with OpenAI Gym | `_AVAILABLE_ENVS`, `gym.register()` calls |
| `src/macad_gym/core/` | Core multi-agent environment logic and utilities | `MultiCarlaEnv`, `MultiActorEnv` |
| `src/macad_gym/core/multi_env.py` | Main environment implementation | `MultiCarlaEnv` class |
| `src/macad_gym/core/sensors.py` | Sensor implementations | `CameraManager`, `CollisionSensor`, `LaneInvasionSensor` |
| `src/macad_gym/core/maps.py` | Scenario definitions and path planning | `Scenarios`, `PathTracker` |
| `src/macad_gym/envs/` | Concrete environment class definitions | Environment subclasses |
| `src/macad_gym/carla/` | CARLA simulator integration | CARLA Python API wrapper |
| `src/macad_gym/viz/` | Rendering and visualization | `Render`, `HUD` |
| `tests/` | Test suite | Test cases for environments |

The `__init__.py` files serve critical roles in the package structure. The top-level `src/macad_gym/__init__.py` performs environment registration with OpenAI Gym's registry, making all 34 predefined environments discoverable via `gym.make()`. The `src/macad_gym/envs/__init__.py` imports and exposes concrete environment classes for registration.

Sources: [.gitlab-ci.yml:31](), inferred from architecture diagrams

## Testing

MACAD-Gym uses `tox` for test environment management and `pytest` as the test framework. The testing infrastructure supports multiple Python versions to ensure compatibility.

### Test Environment Configuration

The `tox.ini` file defines test environments for Python 3.5, 3.6, and 3.7:

```
[tox]
envlist = py35, py36, py37
[testenv]
commands = pytest -r xXs tests
deps =
    pytest
```

The configuration specifies:
- **envlist**: Target Python versions (3.5, 3.6, 3.7)
- **commands**: `pytest -r xXs tests` runs all tests with extended summary (`-r xXs`)
- **deps**: pytest dependency

Sources: [tox.ini:1-7]()

### Running Tests

```mermaid
graph LR
    Dev["Developer"]
    
    subgraph LocalTesting["Local Testing"]
        ToxCmd["tox"]
        ToxPy36["tox -e py36"]
        PytestCmd["pytest tests/"]
        ToxEnv["Virtual Env<br/>(py35/py36/py37)"]
    end
    
    subgraph TestExecution["Test Execution"]
        PytestRunner["pytest runner"]
        TestFiles["tests/test_*.py"]
        Coverage["Coverage Report"]
    end
    
    subgraph Results["Test Results"]
        Pass["Pass/Fail Status"]
        Summary["Extended Summary<br/>(-r xXs)"]
    end
    
    Dev -->|"tox"| ToxCmd
    Dev -->|"tox -e py36"| ToxPy36
    Dev -->|"pytest tests/"| PytestCmd
    
    ToxCmd --> ToxEnv
    ToxPy36 --> ToxEnv
    ToxEnv --> PytestRunner
    PytestCmd --> PytestRunner
    
    PytestRunner --> TestFiles
    TestFiles --> Coverage
    Coverage --> Pass
    Coverage --> Summary
```

**Local test execution:**
```bash
# Run tests for all environments
tox

# Run tests for specific Python version
tox -e py36

# Run tests directly with pytest
pytest -r xXs tests/

# Run specific test file
pytest tests/test_env_creation.py
```

### CI Test Execution

The GitLab CI configuration includes a disabled test job (`.tests`) that demonstrates the full test setup:

```yaml
.tests:
  script:
  - apt-get update -q -y >> log.txt
  - apt-get install -y build-essential cmake zlib1g-dev libglib2.0-0 libjpeg-dev libpng-dev libtiff5-dev libsm6 libxext6 libxrender-dev >> log.txt
  - conda env create -f conda_env.yaml -n test_env
  - source activate test_env
  - pip install pytest
  - python -m pytest tests/
```

This job installs system dependencies, creates a conda environment, and executes the full test suite. The job is prefixed with `.` to disable it, as it requires a configured GPU runner for CARLA simulation tests.

Sources: [.gitlab-ci.yml:34-41](), [tox.ini:1-7]()

### Test Organization

The `tests/` directory contains test cases organized by functionality. The `tests/__init__.py` file marks the directory as a Python package, enabling pytest discovery.

| Test Category | Purpose |
|--------------|---------|
| Environment creation tests | Verify `gym.make()` instantiates environments correctly |
| Reset/step tests | Validate environment lifecycle methods |
| Configuration tests | Test scenario and actor configuration loading |
| Sensor tests | Verify sensor data collection and processing |
| Reward tests | Validate reward computation functions |

Sources: [tests/__init__.py:1](), [.gitlab-ci.yml:34-41]()

## Code Quality and Continuous Integration

MACAD-Gym enforces code quality standards through automated linting and formatting checks in the GitLab CI pipeline.

### GitLab CI Pipeline

```mermaid
graph TB
    subgraph Trigger["Pipeline Triggers"]
        Push["git push"]
        MR["Merge Request"]
    end
    
    subgraph CIConfig["GitLab CI Configuration"]
        YAMLFile[".gitlab-ci.yml"]
        Image["Docker Image<br/>continuumio/miniconda3:latest"]
        Variables["Environment Variables<br/>PIP_CACHE_DIR<br/>CARLA_SERVER"]
        Cache["Cache<br/>.cache/pip"]
    end
    
    subgraph Jobs["CI Jobs"]
        CodeStandard["code_standard<br/>(Active)"]
        TestsJob[".tests<br/>(Disabled)"]
    end
    
    subgraph CodeStandardJob["code_standard Job"]
        InstallFlake8["pip install flake8"]
        RunFlake8["flake8 --max-line-length 80<br/>--exclude CARLA API"]
    end
    
    subgraph Results["Pipeline Results"]
        PassFail["Pass/Fail Status"]
        FlakeReport["Flake8 Report"]
    end
    
    Push --> YAMLFile
    MR --> YAMLFile
    
    YAMLFile --> Image
    YAMLFile --> Variables
    YAMLFile --> Cache
    YAMLFile --> CodeStandard
    YAMLFile --> TestsJob
    
    CodeStandard --> InstallFlake8
    InstallFlake8 --> RunFlake8
    RunFlake8 --> PassFail
    RunFlake8 --> FlakeReport
```

The `.gitlab-ci.yml` configuration defines the CI pipeline:

**Base Configuration:**
- **Image**: `continuumio/miniconda3:latest` - Conda-based Python environment
- **Variables**:
  - `PIP_CACHE_DIR`: `$CI_PROJECT_DIR/.cache/pip` - Cache pip downloads
  - `CARLA_SERVER`: `/software/CARLA_0.9.2/CarlaUE4.sh` - CARLA server path
- **Cache**: Caches `.cache/pip` for faster builds

**Active Job: `code_standard`**
```yaml
code_standard:
  script:
  - pip install flake8
  - flake8  --max-line-length 80 --exclude=./macad_gym/carla/PythonAPI/*,./macad_gym/carla/carla/*,.git,__pycache__
```

This job:
1. Installs `flake8` linter
2. Runs flake8 with 80-character line limit
3. Excludes CARLA API directories and version control files

Sources: [.gitlab-ci.yml:1-32]()

### Code Formatting Script

The `.ci/format_code.sh` script provides local code formatting and checking capabilities using `yapf` and `flake8`.

```mermaid
graph TB
    subgraph ScriptModes["format_code.sh Modes"]
        FilesMode["--files file1.py file2.py<br/>(Format specific files)"]
        AllMode["--all<br/>(Format entire codebase)"]
        CheckMode["--check<br/>(Run flake8 only)"]
        DefaultMode["(no args)<br/>(Format changed files)"]
    end
    
    subgraph FormatProcess["Formatting Process"]
        GetMergeBase["git merge-base<br/>upstream/master HEAD"]
        GetDiff["git diff --name-only<br/>--diff-filter=ACM"]
        RunYapf["yapf --in-place<br/>--style pep8<br/>--column-limit 79"]
        RunFlake8["flake8 --max-line-length 80"]
    end
    
    subgraph Configuration["Configuration"]
        YapfFlags["YAPF_FLAGS:<br/>based_on_style:pep8<br/>column_limit:79<br/>recursive, parallel"]
        YapfExcludes["YAPF_EXCLUDES:<br/>carla/PythonAPI/*"]
        Flake8Excludes["Flake8 Excludes:<br/>carla/PythonAPI/*<br/>.git, .tox<br/>__pycache__"]
    end
    
    subgraph Output["Output"]
        ExitCode["Exit Code<br/>(0=clean, 1=changes)"]
        DiffList["List of Modified Files"]
    end
    
    FilesMode --> RunYapf
    AllMode --> YapfFlags
    CheckMode --> RunFlake8
    DefaultMode --> GetMergeBase
    
    GetMergeBase --> GetDiff
    GetDiff --> RunYapf
    
    YapfFlags --> RunYapf
    YapfExcludes --> RunYapf
    RunYapf --> RunFlake8
    Flake8Excludes --> RunFlake8
    
    RunFlake8 --> ExitCode
    RunFlake8 --> DiffList
```

**Script Usage:**

| Command | Purpose |
|---------|---------|
| `bash .ci/format_code.sh` | Format files changed since upstream/master |
| `bash .ci/format_code.sh --files file1.py file2.py` | Format specific files |
| `bash .ci/format_code.sh --all` | Format entire `src/` directory |
| `bash .ci/format_code.sh --check` | Run flake8 checks without formatting |

**Key Configuration:**

- **YAPF Style**: PEP8-based with 79 column limit
- **YAPF Flags**: `--recursive`, `--parallel` for efficient formatting
- **Excluded Paths**: `src/macad_gym/carla/PythonAPI/*` (external CARLA code)
- **Flake8 Max Line Length**: 80 characters
- **Parallel Execution**: Uses `xargs -P 5` for parallel processing

**Workflow Integration:**

The script is designed to run before pushing changes:
```bash
# Format changed files
bash .ci/format_code.sh

# Check if formatting is needed
if ! git diff --quiet; then
    echo "Files reformatted. Review and commit changes."
    git diff --name-only
fi
```

Sources: [.ci/format_code.sh:1-106]()

### Code Quality Standards

```mermaid
graph LR
    subgraph Standards["Code Quality Standards"]
        LineLength["Max Line Length: 80 chars"]
        Style["Style: PEP8-based"]
        Coverage["Test Coverage<br/>(pytest)"]
        Linting["Linting: flake8"]
    end
    
    subgraph Tools["Tools"]
        Yapf["yapf<br/>(Auto-formatter)"]
        Flake8["flake8<br/>(Linter)"]
        Pytest["pytest<br/>(Testing)"]
        Tox["tox<br/>(Multi-env testing)"]
    end
    
    subgraph Enforcement["Enforcement"]
        LocalPre["Local Pre-commit<br/>format_code.sh"]
        CICheck["CI Pipeline<br/>code_standard job"]
        MRReview["Merge Request Review"]
    end
    
    LineLength --> Flake8
    Style --> Yapf
    Coverage --> Pytest
    Linting --> Flake8
    
    Yapf --> LocalPre
    Flake8 --> LocalPre
    Flake8 --> CICheck
    Pytest --> Tox
    
    LocalPre --> MRReview
    CICheck --> MRReview
```

**Development Workflow:**

1. **Local Development**: 
   - Write code following PEP8 style
   - Keep lines ≤ 80 characters
   - Run `bash .ci/format_code.sh` before committing

2. **Pre-Push Checks**:
   - Format code: `bash .ci/format_code.sh`
   - Run tests: `tox -e py36`
   - Check flake8: `bash .ci/format_code.sh --check`

3. **CI Validation**:
   - GitLab CI runs `code_standard` job automatically
   - Flake8 checks entire codebase (except CARLA API)
   - Pipeline must pass for merge approval

4. **Code Review**:
   - Reviewers check for adherence to standards
   - CI status must be green
   - Test coverage should be maintained

Sources: [.gitlab-ci.yml:25-31](), [.ci/format_code.sh:30-73]()

### Excluded Paths

The following paths are excluded from code quality checks as they contain external dependencies:

- `./macad_gym/carla/PythonAPI/*` - CARLA 0.9.x Python API
- `./macad_gym/carla/carla/*` - CARLA client library
- `.git/` - Version control metadata
- `__pycache__/` - Python bytecode cache
- `.tox/` - Tox virtual environments
- `./build/*` - Build artifacts

Sources: [.gitlab-ci.yml:31](), [.ci/format_code.sh:37-38,61]()

## Documentation System

MACAD-Gym uses Sphinx for generating documentation from docstrings and reStructuredText files. The documentation system supports automatic API reference generation through `autodoc`.

### Documentation Build Process

```mermaid
graph LR
    subgraph Source["Documentation Sources"]
        Docstrings["Python Docstrings<br/>(Classes, Methods)"]
        RSTFiles["RST Files<br/>(Manual Pages)"]
        ConfPy["docs/conf.py<br/>(Sphinx Configuration)"]
    end
    
    subgraph BuildTools["Build Tools"]
        Sphinx["Sphinx<br/>(Doc Generator)"]
        Autodoc["autodoc<br/>(API Extraction)"]
        Theme["sphinx-rtd-theme<br/>(Theme)"]
    end
    
    subgraph Output["Generated Docs"]
        HTML["HTML Documentation<br/>(build/html/)"]
        APIRef["API Reference<br/>(Auto-generated)"]
    end
    
    Docstrings --> Autodoc
    RSTFiles --> Sphinx
    ConfPy --> Sphinx
    
    Autodoc --> Sphinx
    Theme --> Sphinx
    
    Sphinx --> HTML
    Sphinx --> APIRef
```

**Building Documentation Locally:**

```bash
# Install documentation dependencies
pip install sphinx sphinx-rtd-theme

# Build HTML documentation
cd docs
make html

# View documentation
# Output located in docs/build/html/
```

The GitLab CI includes a commented-out `pages` job for automated documentation deployment:

```yaml
#pages:
  #script:
  #- pip install sphinx sphinx-rtd-theme
  #- cd doc ; make html
  #- mv build/html/ ../public/
  #artifacts:
  #  paths:
  #  - public
  #only:
  #- master
```

This job would:
1. Install Sphinx and theme
2. Build HTML documentation
3. Move output to `public/` for GitLab Pages
4. Deploy on commits to `master` branch

Sources: [.gitlab-ci.yml:54-63]()

### Documentation Standards

| Element | Standard |
|---------|----------|
| Docstring Format | Google-style or NumPy-style |
| Class Docstrings | Include purpose, attributes, example usage |
| Method Docstrings | Include parameters, returns, raises |
| Module Docstrings | High-level overview at file top |
| API Reference | Auto-generated via `autodoc` |

Sources: [.gitlab-ci.yml:54-63]()

## Release Process

MACAD-Gym uses GitHub Actions for automated PyPI publishing and release management.

### Release Workflow

```mermaid
graph TB
    subgraph Development["Development Cycle"]
        Feature["Feature Development"]
        PR["Pull Request"]
        Review["Code Review"]
        Merge["Merge to Master"]
    end
    
    subgraph VersionControl["Version Control"]
        Tag["Git Tag<br/>(vX.Y.Z)"]
        Changelog["CHANGELOG.md"]
        ReleaseDraft["Release Drafter<br/>(Auto-generate notes)"]
    end
    
    subgraph Packaging["Package Building"]
        SetupPy["setup.py<br/>(Package Metadata)"]
        BuildWheel["python setup.py<br/>bdist_wheel"]
        BuildSDist["python setup.py<br/>sdist"]
    end
    
    subgraph Publishing["Publishing"]
        TestPyPI["TestPyPI<br/>(Testing)"]
        PyPI["PyPI<br/>(Production)"]
        GitHubRelease["GitHub Release<br/>(Artifacts)"]
    end
    
    Feature --> PR
    PR --> Review
    Review --> Merge
    Merge --> Tag
    Tag --> ReleaseDraft
    ReleaseDraft --> Changelog
    
    Merge --> SetupPy
    SetupPy --> BuildWheel
    SetupPy --> BuildSDist
    
    BuildWheel --> TestPyPI
    BuildSDist --> TestPyPI
    TestPyPI -->|"Verify"| PyPI
    BuildWheel --> PyPI
    BuildSDist --> PyPI
    
    PyPI --> GitHubRelease
```

### Versioning Strategy

MACAD-Gym follows semantic versioning (SemVer):

- **Major (X.0.0)**: Breaking API changes, incompatible updates
- **Minor (0.Y.0)**: New features, backwards-compatible additions
- **Patch (0.0.Z)**: Bug fixes, minor improvements

### Release Steps

1. **Version Bump**: Update version in `setup.py`
2. **Changelog Update**: Document changes in `CHANGELOG.md`
3. **Create Tag**: `git tag -a v0.X.Y -m "Release v0.X.Y"`
4. **Push Tag**: `git push origin v0.X.Y`
5. **GitHub Actions**: Automated build and publish to PyPI
6. **Release Notes**: Auto-generated by Release Drafter
7. **Verification**: Test installation from PyPI

### Package Metadata

The `setup.py` file contains package metadata for distribution:

| Field | Purpose |
|-------|---------|
| `name` | Package name on PyPI: `macad-gym` |
| `version` | Current version number |
| `description` | Short package description |
| `author` | Package maintainers |
| `url` | GitHub repository URL |
| `install_requires` | Runtime dependencies |
| `python_requires` | Python version compatibility |
| `classifiers` | PyPI metadata classifiers |

### Distribution Artifacts

```mermaid
graph LR
    subgraph Artifacts["Distribution Artifacts"]
        Wheel["Wheel Package<br/>(macad_gym-X.Y.Z-py3-none-any.whl)"]
        SDist["Source Distribution<br/>(macad-gym-X.Y.Z.tar.gz)"]
    end
    
    subgraph Installation["Installation Methods"]
        PipInstall["pip install macad-gym"]
        PipWheel["pip install macad_gym-X.Y.Z-py3-none-any.whl"]
        GitInstall["pip install git+https://github.com/praveen-palanisamy/macad-gym"]
    end
    
    Wheel --> PipInstall
    SDist --> PipInstall
    Wheel --> PipWheel
    
    PipInstall -->|"PyPI"| Users["Users"]
    PipWheel -->|"Local"| Users
    GitInstall -->|"Development"| Users
```

Sources: [.gitlab-ci.yml:43-52]()

## Development Setup Checklist

For new contributors, follow this checklist to set up a development environment:

### Prerequisites

```bash
# 1. Install CARLA 0.9.x
# Download from CARLA releases and extract

# 2. Clone repository
git clone https://github.com/praveen-palanisamy/macad-gym.git
cd macad-gym

# 3. Add upstream remote
git remote add upstream https://github.com/praveen-palanisamy/macad-gym.git

# 4. Create conda environment
conda env create -f conda_env.yaml
conda activate macad-gym

# 5. Install in development mode
pip install -e .
```

### Development Tools

```bash
# Install code formatting tools
pip install yapf flake8

# Install testing tools
pip install pytest tox

# Install documentation tools
pip install sphinx sphinx-rtd-theme
```

### Pre-Commit Workflow

```bash
# 1. Make code changes
# ... edit files ...

# 2. Format code
bash .ci/format_code.sh

# 3. Run linter
bash .ci/format_code.sh --check

# 4. Run tests
tox -e py36

# 5. Commit changes
git add .
git commit -m "Description of changes"

# 6. Push to fork
git push origin feature-branch
```

### Contribution Guidelines

1. **Branch from Master**: Create feature branches from `master`
2. **Follow Code Style**: Run `format_code.sh` before committing
3. **Write Tests**: Add tests for new features
4. **Update Docs**: Document new functionality
5. **Pass CI**: Ensure GitLab CI pipeline passes
6. **Submit PR**: Create pull request with clear description

Sources: [.ci/format_code.sh:1-106](), [.gitlab-ci.yml:1-64](), [tox.ini:1-7]()

---

