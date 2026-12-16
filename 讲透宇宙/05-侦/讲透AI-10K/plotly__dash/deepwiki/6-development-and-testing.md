<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/dash · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [dash/development/__init__.py](dash/development/__init__.py)
- [dash/renovate.json](dash/renovate.json)
- [tests/integration/callbacks/test_prevent_update.py](tests/integration/callbacks/test_prevent_update.py)

</details>



This document provides comprehensive guidance for developers contributing to the Dash framework. It covers environment setup, the build system, testing infrastructure, and the CI/CD pipeline. The information applies to development on the core Dash repository, including the Python backend, JavaScript frontend (dash-renderer), and component libraries (dash-core-components, dash-html-components, dash-table).

For information about the testing utilities available to Dash application developers, see [Testing Framework](#6.3). For details on framework extension mechanisms, see [Hooks System](#5.2).

---

## Development Workflow Overview

The development workflow for Dash involves multiple interconnected systems spanning Python and JavaScript ecosystems. The following diagram illustrates the complete development cycle:

```mermaid
graph TB
    subgraph "Source Code"
        PyCode["Python Code<br/>dash/*.py"]
        JSCode["JavaScript Code<br/>dash-renderer/src/<br/>components/*/src/"]
        TestCode["Test Code<br/>tests/unit/<br/>tests/integration/"]
    end
    
    subgraph "Local Development Tools"
        Format["npm run format<br/>black, eslint, prettier"]
        Lint["npm run lint<br/>flake8, pylint"]
        Build["Build System<br/>npm run build<br/>dash-update-components"]
    end
    
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests<br/>pytest tests/unit<br/>jest (renderer)"]
        IntegTests["Integration Tests<br/>pytest tests/integration"]
        Fixtures["Test Fixtures<br/>dash_duo<br/>ThreadedRunner"]
    end
    
    subgraph "CI Pipeline"
        CircleCI["CircleCI<br/>.circleci/config.yml"]
        LintJob["lint-unit job"]
        TestJob["test job<br/>parallelism: 3"]
        PercyJob["Visual Tests<br/>Percy snapshots"]
    end
    
    PyCode --> Format
    JSCode --> Format
    Format --> Lint
    Lint --> Build
    
    Build --> UnitTests
    Build --> IntegTests
    
    IntegTests --> Fixtures
    
    PyCode --> CircleCI
    JSCode --> CircleCI
    TestCode --> CircleCI
    
    CircleCI --> LintJob
    CircleCI --> TestJob
    CircleCI --> PercyJob
    
    TestJob --> Fixtures
```

**Sources:** [CONTRIBUTING.md:1-238](), [README.md:1-62]()

---

## Prerequisites and System Requirements

### Required Software

Development on Dash requires several software packages to be installed:

| Component | Purpose | Installation Method |
|-----------|---------|-------------------|
| Python 3.8+ | Backend development and testing | System package manager or python.org |
| Node.js (latest) | JavaScript build tooling | `nvm` (Node Version Manager) |
| npm | JavaScript package management | Installed with Node.js |
| ChromeDriver | Selenium-based integration testing | Match Chrome browser version |
| Git | Version control | System package manager |

**Node Version Manager (nvm)**

The `nvm` tool is recommended for managing Node.js installations. On Windows, use [nvm-windows](https://github.com/coreybutler/nvm-windows) instead of the standard `nvm`:

```bash
# Install and activate latest Node.js
nvm install latest
nvm use latest

# Verify installation
node -v
npm -v
```

**ChromeDriver Installation**

ChromeDriver must match the installed Chrome browser version. It is required for running Selenium-based integration tests. Installation guides are available for [Mac](https://www.kenst.com/2015/03/installing-chromedriver-on-mac-osx/) and [Windows](http://jonathansoma.com/lede/foundations-2018/classes/selenium/selenium-windows-install/).

**Sources:** [CONTRIBUTING.md:20-57](), [CONTRIBUTING.md:207-210]()

---

## Repository Setup

### Fork and Clone

Development should be performed in a fork of the main repository:

1. **Fork the repository** on GitHub from the `dev` branch
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/<your_user_name>/dash.git
   # or using SSH
   git clone git@github.com:<your_user_name>/dash.git
   ```
3. **Create a feature branch** for your work

The GitHub flow model is used: create a feature branch and submit a pull request against the default branch.

**Sources:** [CONTRIBUTING.md:6-18](), [CONTRIBUTING.md:158-160]()

### Python Virtual Environment

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate  # or use . instead of source
```

**Windows (Git Bash):**
```bash
python -m venv venv
source venv/scripts/activate
```

**PyCharm Integration:** PyCharm can automatically manage Python virtual environments through the Python Interpreter tool and activate them in the integrated Git Bash terminal.

**Sources:** [CONTRIBUTING.md:78-90]()

---

## Build System Architecture

The Dash build system orchestrates compilation of multiple component packages and the renderer. The following diagram maps the build process:

```mermaid
graph LR
    subgraph "Source Artifacts"
        JSX["React Components<br/>.jsx, .tsx files"]
        RendererSrc["Renderer Source<br/>dash-renderer/src/"]
        PackageJSON["package.json files"]
    end
    
    subgraph "Build Commands"
        NpmCI["npm ci<br/>Install locked deps"]
        NpmBuild["npm run build<br/>(Linux/Mac)"]
        FirstBuild["npm run first-build<br/>(Windows)"]
        RendererBuild["renderer build<br/>CLI tool"]
        UpdateComponents["dash-update-components<br/>CLI tool"]
    end
    
    subgraph "Build Outputs"
        JSBundles["JavaScript Bundles<br/>dash_*.min.js"]
        PyComponents["Python Components<br/>dcc, html, table"]
        RendererBundle["Renderer Bundle<br/>dash_renderer/"]
        Digest["digest.json<br/>Content hashes"]
    end
    
    PackageJSON --> NpmCI
    NpmCI --> NpmBuild
    NpmCI --> FirstBuild
    
    NpmBuild --> UpdateComponents
    FirstBuild --> UpdateComponents
    
    RendererSrc --> RendererBuild
    RendererBuild --> RendererBundle
    RendererBuild --> Digest
    
    JSX --> UpdateComponents
    UpdateComponents --> JSBundles
    UpdateComponents --> PyComponents
```

**Sources:** [CONTRIBUTING.md:59-156]()

### Initial Build Process

After cloning and setting up the virtual environment, perform the initial build:

```bash
# Install Python dependencies
pip install -e .[ci,dev,testing,celery,diskcache]

# Install JavaScript dependencies (locked versions)
npm ci

# Build all components and renderer
npm run build          # Linux/Mac
npm run first-build    # Windows
```

The `npm run build` command executes `renderer build` and builds all component packages (dcc, html, table). On Windows, `npm run first-build` adds extra platform-specific setup steps.

**Sources:** [CONTRIBUTING.md:92-111]()

### Incremental Builds

For incremental development on a single component library:

```bash
# Build only dash-core-components
dash-update-components "dash-core-components"
```

The `dash-update-components` CLI tool can target specific packages or update all by default.

**Sources:** [CONTRIBUTING.md:112-117](), [CONTRIBUTING.md:154-156]()

### Renderer Build Tool

The `renderer` CLI tool provides granular control over the dash-renderer build process:

| Command | Description |
|---------|-------------|
| `renderer clean` | Delete previously generated assets |
| `renderer npm` | Install npm modules from `package.json` |
| `renderer bundles` | Bundle renderer assets and generate `__init__.py` |
| `renderer digest` | Compute content hashes of assets to `digest.json` |
| `renderer build` | Execute clean → npm → bundles → digest |
| `renderer build local` | Same as build, plus generate source maps |

The `package.json` file at [dash-renderer/package.json]() is the single source of truth for renderer version and npm dependencies. The `package-lock.json` file locks dependency versions.

**Sources:** [CONTRIBUTING.md:134-152]()

### Test Component Setup

Build and install components used in tests:

```bash
npm run setup-tests.py  # Python tests
npm run setup-tests.R   # R tests
```

**Sources:** [CONTRIBUTING.md:119-122]()

---

## Testing Framework Architecture

Dash uses a multi-layered testing approach combining Python and JavaScript test frameworks:

```mermaid
graph TB
    subgraph "Test Framework Stack"
        Pytest["pytest<br/>Python test automation"]
        Jest["jest<br/>JavaScript unit tests"]
        Selenium["Selenium WebDriver<br/>Browser automation"]
        Percy["Percy<br/>Visual regression testing"]
    end
    
    subgraph "Test Fixtures"
        DashDuo["dash_duo<br/>Core testing fixture"]
        ThreadedRunner["ThreadedRunner<br/>In-process server"]
        ProcessRunner["ProcessRunner<br/>Separate process"]
        RRunner["RRunner<br/>R backend"]
        JuliaRunner["JuliaRunner<br/>Julia backend"]
    end
    
    subgraph "Test Suites"
        UnitPy["tests/unit/<br/>Python unit tests"]
        UnitJS["dash-renderer/<br/>npm run test"]
        Integration["tests/integration/<br/>Browser-based tests"]
    end
    
    Pytest --> DashDuo
    Selenium --> DashDuo
    Percy --> DashDuo
    
    DashDuo --> ThreadedRunner
    DashDuo --> ProcessRunner
    DashDuo --> RRunner
    DashDuo --> JuliaRunner
    
    Pytest --> UnitPy
    Jest --> UnitJS
    Pytest --> Integration
    Selenium --> Integration
    Percy --> Integration
```

**Sources:** [CONTRIBUTING.md:205-221]()

### Test Automation Frameworks

**pytest** is the primary test automation framework for Python code. Tests can be executed with various scope filters:

```bash
# Run all tests
pytest

# Run specific directory
pytest tests/unit

# Run specific test by ID pattern
pytest -k cbcx004      # Single test
pytest -k cbcx         # All tests in file
```

The test case ID convention follows the pattern: `test_<module><test_number>_<description>`.

**jest** runs JavaScript unit tests for the renderer:

```bash
cd dash-renderer
npm run test
```

**Sources:** [CONTRIBUTING.md:205-211]()

### The dash_duo Fixture

The `dash_duo` fixture is the central testing utility provided by the `dash.testing` framework. It combines a Selenium WebDriver with server management capabilities:

```python
def test_cbpu001_aborted_callback(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div([...])
    
    @app.callback(...)
    def callback1(value):
        ...
    
    dash_duo.start_server(app)
    dash_duo.find_element("#input")
    dash_duo.wait_for_text_to_equal("#output", "expected")
    dash_duo.percy_snapshot(name="test-state")
```

**Sources:** [tests/integration/callbacks/test_prevent_update.py:12-71]()

### Application Runners

The `dash_duo` fixture supports multiple application runner backends:

| Runner | Purpose | Use Case |
|--------|---------|----------|
| `ThreadedRunner` | Run server in thread | Fast, default for Python |
| `ProcessRunner` | Run server in subprocess | Isolation, background callbacks |
| `RRunner` | Run R-based Dash apps | Testing R backend compatibility |
| `JuliaRunner` | Run Julia-based Dash apps | Testing Julia backend compatibility |

These runners enable testing across different deployment scenarios and backend languages.

**Sources:** Inferred from Diagram 4 in high-level architecture

---

## Integration Testing Patterns

Integration tests verify end-to-end behavior using real browser automation. The following diagram shows the integration test execution flow:

```mermaid
sequenceDiagram
    participant Test as "Test Function<br/>test_*.py"
    participant Duo as "dash_duo Fixture<br/>Selenium + Server"
    participant Browser as "Chrome Browser<br/>WebDriver"
    participant Server as "Flask Server<br/>Dash App"
    participant Percy as "Percy API<br/>Visual Snapshots"
    
    Test->>Duo: start_server(app)
    Duo->>Server: Start on localhost
    Duo->>Browser: Navigate to URL
    
    Test->>Duo: find_element("#input")
    Duo->>Browser: WebDriver find
    Browser-->>Duo: Element reference
    
    Test->>Browser: element.send_keys("text")
    Browser->>Server: User interaction
    Server->>Server: Callback execution
    Server-->>Browser: Updated props
    Browser->>Browser: Re-render
    
    Test->>Duo: wait_for_text_to_equal("#output", "result")
    Duo->>Browser: Poll for condition
    Browser-->>Duo: Text matches
    
    Test->>Duo: percy_snapshot(name="state")
    Duo->>Browser: Capture DOM snapshot
    Duo->>Percy: Upload snapshot
    Percy-->>Duo: Comparison result
```

**Sources:** [tests/integration/callbacks/test_prevent_update.py:1-170]()

### Common Test Patterns

**Callback Prevention Testing:**

The test at [tests/integration/callbacks/test_prevent_update.py:12-71]() demonstrates testing callback prevention with `PreventUpdate` and `no_update`:

```python
@app.callback(Output("output1", "children"), [Input("input", "value")])
def callback1(value):
    callback1_count.value += 1
    if callback1_count.value > 2:
        return no_update
    raise PreventUpdate("testing callback does not update")
```

The test verifies:
- Callbacks raising `PreventUpdate` do not update outputs
- Returning `no_update` prevents updates
- Dependent callbacks are not triggered
- UI state remains unchanged

**Multi-Output Testing:**

Test at [tests/integration/callbacks/test_prevent_update.py:74-106]() verifies partial updates with `no_update`:

```python
@app.callback(
    [Output("n1", "children"), Output("n2", "children"), Output("n3", "children")],
    [Input("btn", "n_clicks")]
)
def show_clicks(n):
    return [
        no_update if n and n > 4 else n,
        no_update if n and n > 2 else n,
        copy(no_update),  # Mock caching scenario
    ]
```

**Chained Callback Testing:**

Test at [tests/integration/callbacks/test_prevent_update.py:108-170]() validates callback chains with conditional `no_update`:

- Verifies that `no_update` in intermediate callbacks blocks dependent callbacks
- Confirms that same values (not `no_update`) still trigger dependencies
- Tests state propagation across multiple callback layers

**Sources:** [tests/integration/callbacks/test_prevent_update.py:1-170]()

### Percy Visual Testing

Percy integration enables visual regression testing. The `dash_duo.percy_snapshot()` method captures DOM state and compares it against baseline snapshots:

```python
dash_duo.percy_snapshot(name="aborted")
```

Percy snapshots are captured during test execution and finalized by the CI pipeline for comparison.

**Sources:** [tests/integration/callbacks/test_prevent_update.py:71]()

---

## CI/CD Pipeline

The CI/CD pipeline is implemented using CircleCI and defined in [.circleci/config.yml](). The following diagram illustrates the pipeline structure:

```mermaid
graph TB
    subgraph "Trigger"
        Push["Git Push<br/>to GitHub"]
    end
    
    subgraph "CircleCI Jobs"
        InstallDeps["install-dependencies<br/>Python 3.8 & 3.12<br/>Node.js setup"]
        LintUnit["lint-unit<br/>flake8, pylint<br/>eslint, prettier"]
        TestMain["test<br/>Integration tests<br/>parallelism: 3"]
        TestComponents["Component Tests<br/>dcc, html, table<br/>Separate jobs"]
    end
    
    subgraph "Test Execution"
        Matrix["Test Matrix<br/>Python versions<br/>Browser versions"]
        Parallel["Parallel Execution<br/>3 workers"]
        Selenium["Selenium Tests<br/>ChromeDriver"]
    end
    
    subgraph "Finalization"
        PercyFinalize["percy/finalize_all<br/>Visual comparison"]
        Artifacts["Store Artifacts<br/>Test results<br/>Build outputs"]
    end
    
    Push --> InstallDeps
    InstallDeps --> LintUnit
    InstallDeps --> TestMain
    InstallDeps --> TestComponents
    
    TestMain --> Matrix
    Matrix --> Parallel
    Parallel --> Selenium
    
    TestMain --> PercyFinalize
    TestComponents --> PercyFinalize
    PercyFinalize --> Artifacts
```

**Sources:** Inferred from Diagram 4 in high-level architecture

### CI Job Definitions

The CircleCI configuration defines several job types:

| Job Name | Purpose | Key Steps |
|----------|---------|-----------|
| `install-dependencies` | Set up Python and Node.js environments | Install Python 3.8/3.12, Node.js, dependencies |
| `lint-unit` | Code style validation | Run flake8, pylint, eslint, prettier |
| `test` | Main integration test suite | Run pytest with parallelism: 3 |
| Component tests | Test individual component libraries | Build and test dcc, html, table separately |
| `percy/finalize_all` | Finalize visual regression tests | Aggregate Percy snapshots |

**Test Parallelization:**

The `test` job uses `parallelism: 3` to split integration tests across three workers, significantly reducing CI runtime.

**Sources:** Inferred from Diagram 4 and [CONTRIBUTING.md:203-204]()

---

## Contributing Guidelines

### Code Style Requirements

Dash enforces code style through automated linting:

**Python:**
- `black` - Code formatting
- `flake8` - Linting
- `pylint` - Static analysis

**JavaScript:**
- `eslint` - Linting
- `prettier` - Code formatting

Run formatters and linters locally:

```bash
npm run format  # Format Python and JavaScript
npm run lint    # Lint Python and JavaScript
```

**Sources:** [CONTRIBUTING.md:201-203]()

### Commit Organization

For pull requests with significant changes:

1. **Organize commits logically** - Group related changes into atomic commits
2. **Use descriptive commit messages** - Explain the "why" not just the "what"
3. **Consider reviewers** - Logical commits make code review more efficient
4. **Enable cherry-picking** - Granular commits facilitate selective backporting

Example: [plotly/dash-core-components#548](https://github.com/plotly/dash-core-components/pull/548) demonstrates well-organized commits.

**Sources:** [CONTRIBUTING.md:161-168]()

### Emoji Conventions

Plotly uses emoji in commit messages and code reviews:

**Commit Message Emoji:**
- See [gitmoji.carloscuesta.me](https://gitmoji.carloscuesta.me/) for a comprehensive list

**Code Review Emoji:**

| Emoji | Meaning |
|-------|---------|
| 💃 `:dancer:` | Approved, ready to merge |
| 🐮 `:cow2:` | Minor coding style suggestion |
| 🐯 `:tiger2:` | Needs more tests |
| 🐍 `:snake:` | Security concern |
| 🐐 `:goat:` | Grammar correction |
| 😸 `:smile_cat:` | Great code! |
| 👯 `:dolls:` | Documentation issue |
| 💊 `:pill:` | Performance improvement |
| 🔪 `:hocho:` | Large code removal |
| 🐛 `:bug:` | Bug identified |
| 🐫 🌴 `:camel:` `:palm_tree:` | DRY principle violation |
| 👾 `:space_invader:` | Spacing issue |
| 🍝 `:spaghetti:` | Copy-pasta code |

**Sources:** [CONTRIBUTING.md:177-200]()

### Pull Request Checklist

The PR template at [.github/pull_request_template.md:1-17]() defines the contributor checklist:

- [ ] Break down PR scope into TODO tasks
- [ ] Run tests locally and verify they pass
- [ ] Add tests for new features or bug fixes
- [ ] Add entry in `CHANGELOG.md` (if applicable)
- [ ] Link related documentation PRs or community threads

**Sources:** [.github/pull_request_template.md:1-17]()

### Git Workflow

1. **Fork** from the `dev` branch
2. **Create feature branch** in your fork
3. **Commit** changes with organized commits
4. **Test locally** using `pytest` and relevant test suites
5. **Submit PR** against the `dev` branch
6. **Address review feedback** with additional commits or rebasing
7. **Merge** when approved (indicated by 💃 emoji)

**Sources:** [CONTRIBUTING.md:158-160]()

---

## Development Tools Configuration

### Git Desktop Clients

Recommended GUI tools for managing commits:
- [GitKraken](https://www.gitkraken.com/git-client)
- [GitHub Desktop](https://desktop.github.com/)

**Sources:** [CONTRIBUTING.md:170-176]()

### Windows-Specific Considerations

**Use Bash Terminal:**

The build scripts are designed for Bash. On Windows, use Git Bash (installed with Git) rather than PowerShell or Command Prompt to avoid build failures.

**Build Command:**

Windows requires a special first-build command that adds platform-specific setup:

```bash
npm run first-build  # Instead of npm run build
```

**Sources:** [CONTRIBUTING.md:60-110]()

### PyCharm Integration

PyCharm provides integrated Python environment management:

1. Open the `dash` repository directory as a project
2. Configure Python Interpreter via settings
3. Open Git Bash terminal in PyCharm - it auto-activates the virtual environment
4. Verify with `pip --version` showing the virtual environment path

**Sources:** [CONTRIBUTING.md:69-76]()

---

## Verification and Validation

After completing the build process, verify the installation:

```bash
pip list | grep dash
```

Expected output:
```
dash                            <version>    /path/to/local/dash/repo/
```

This confirms that Dash is installed in editable mode from your local repository.

**Sources:** [CONTRIBUTING.md:124-133]()

---

## Community Standards

The Dash project follows the [Contributor Covenant Code of Conduct](https://contributor-covenant.org/version/1/4/) to maintain an inclusive and welcoming community. Key principles:

- Use welcoming and inclusive language
- Be respectful of differing viewpoints
- Accept constructive criticism gracefully
- Focus on community benefit
- Show empathy to community members

Project maintainers have the right to remove contributions or ban contributors who violate these standards.

**Sources:** [CODE_OF_CONDUCT.md:1-47]()

---

