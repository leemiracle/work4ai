<!-- source: DeepWiki mcp.deepwiki.com · repo gradio-app/gradio · page 8 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [client/python/scripts/test.sh](client/python/scripts/test.sh)
- [client/python/test/requirements.txt](client/python/test/requirements.txt)
- [demo/theme_new_step_3/run.ipynb](demo/theme_new_step_3/run.ipynb)
- [demo/theme_new_step_3/run.py](demo/theme_new_step_3/run.py)
- [demo/theme_soft/run.ipynb](demo/theme_soft/run.ipynb)
- [demo/theme_soft/run.py](demo/theme_soft/run.py)
- [gradio/cli/commands/components/files/tsconfig.json](gradio/cli/commands/components/files/tsconfig.json)
- [js/README.md](js/README.md)
- [js/dataframe/shared/EmptyRowButton.svelte](js/dataframe/shared/EmptyRowButton.svelte)
- [js/dataframe/shared/RowNumber.svelte](js/dataframe/shared/RowNumber.svelte)
- [js/preview/src/_deepmerge_internal.ts](js/preview/src/_deepmerge_internal.ts)
- [js/spa/test/dataframe_colorful.spec.ts](js/spa/test/dataframe_colorful.spec.ts)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [scripts/create_test_requirements.sh](scripts/create_test_requirements.sh)
- [scripts/format_backend.sh](scripts/format_backend.sh)
- [scripts/format_frontend.sh](scripts/format_frontend.sh)
- [scripts/helpers.sh](scripts/helpers.sh)
- [scripts/install_gradio.sh](scripts/install_gradio.sh)
- [scripts/install_test_requirements.sh](scripts/install_test_requirements.sh)
- [scripts/lint_backend.sh](scripts/lint_backend.sh)
- [scripts/run_backend_tests.sh](scripts/run_backend_tests.sh)
- [scripts/run_frontend.sh](scripts/run_frontend.sh)
- [test/requirements.in](test/requirements.in)
- [test/requirements.txt](test/requirements.txt)

</details>



This page provides an overview of Gradio's testing and development systems, including the testing frameworks, development tools, and quality assurance processes that ensure code reliability and maintainability.

**For detailed testing setup and execution instructions, see [Testing Infrastructure](#8.1).**  
**For contribution guidelines and development workflows, see [Contributing to Gradio](#8.2).**

## System Architecture Overview

### Testing and Development System Components

The Gradio testing and development infrastructure consists of multiple interconnected systems that work together to ensure code quality and facilitate contributions.

**Testing System Architecture**

```mermaid
graph TB
    subgraph "Python Backend Testing"
        pytest["pytest<br/>(test/requirements.txt)"]
        pytest_asyncio["pytest-asyncio<br/>(async tests)"]
        pytest_xdist["pytest-xdist<br/>(parallel execution)"]
        ruff["ruff<br/>(linting/formatting)"]
    end
    
    subgraph "JavaScript Frontend Testing"
        vitest["vitest<br/>(unit tests)"]
        playwright["playwright<br/>(E2E tests)"]
        storybook["storybook<br/>(component stories)"]
        chromatic["chromatic<br/>(visual regression)"]
    end
    
    subgraph "Quality Assurance Scripts"
        run_backend_tests["scripts/run_backend_tests.sh"]
        format_backend["scripts/format_backend.sh"]
        format_frontend["scripts/format_frontend.sh"]
        lint_backend["scripts/lint_backend.sh"]
    end
    
    subgraph "CI/CD Automation"
        github_actions["GitHub Actions"]
        test_python_workflow[".github/workflows/test-python.yml"]
        test_js_workflow[".github/workflows/tests-js.yml"]
        test_functional_workflow[".github/workflows/test-functional.yml"]
    end
    
    subgraph "Development Tools"
        install_gradio["scripts/install_gradio.sh"]
        install_test_reqs["scripts/install_test_requirements.sh"]
        run_frontend["scripts/run_frontend.sh"]
        build_frontend["scripts/build_frontend.sh"]
    end
    
    pytest --> run_backend_tests
    ruff --> format_backend
    ruff --> lint_backend
    vitest --> test_js_workflow
    playwright --> test_functional_workflow
    
    run_backend_tests --> test_python_workflow
    format_backend --> test_python_workflow
    format_frontend --> test_js_workflow
    
    install_gradio --> Development
    install_test_reqs --> Development
    run_frontend --> Development
    
    github_actions --> test_python_workflow
    github_actions --> test_js_workflow
    github_actions --> test_functional_workflow
```

Sources: [test/requirements.txt:242-255](), [scripts/run_backend_tests.sh:1-7](), [scripts/format_backend.sh:1-9](), [scripts/format_frontend.sh:1-12](), [scripts/lint_backend.sh:1-7](), [scripts/install_gradio.sh:1-13](), [scripts/install_test_requirements.sh:1-13](), [scripts/run_frontend.sh:1-11](), [scripts/build_frontend.sh:1-13]()

## Testing Framework Overview

Gradio uses a multi-layered testing approach that covers both backend Python code and frontend JavaScript components.

### Backend Testing: pytest Ecosystem

The Python backend uses `pytest` as the core testing framework with specialized plugins for different testing scenarios.

**pytest Configuration and Plugins**

```mermaid
graph LR
    subgraph "pytest Core"
        pytest["pytest==8.3.4"]
    end
    
    subgraph "Test Execution Plugins"
        pytest_asyncio["pytest-asyncio==0.25.3<br/>(async test support)"]
        pytest_xdist["pytest-xdist==3.6.1<br/>(parallel execution)"]
        pytest_rerunfailures["pytest-rerunfailures==15.0<br/>(flaky test handling)"]
    end
    
    subgraph "Quality Plugins"
        pytest_cov["pytest-cov==6.0.0<br/>(coverage reporting)"]
        coverage["coverage==7.6.10<br/>(coverage.xml)"]
    end
    
    subgraph "Test Utilities"
        hypothesis["hypothesis==6.124.7<br/>(property-based testing)"]
        respx["respx==0.22.0<br/>(HTTP mocking)"]
    end
    
    pytest --> pytest_asyncio
    pytest --> pytest_xdist
    pytest --> pytest_rerunfailures
    pytest --> pytest_cov
    pytest_cov --> coverage
    pytest --> hypothesis
    pytest --> respx
```

| Plugin | Purpose | Key Files |
|--------|---------|-----------|
| `pytest` | Core test framework | `test/*.py` |
| `pytest-asyncio` | Async/await test support | Tests with async functions |
| `pytest-xdist` | Parallel test execution | Invoked with `-n auto` flag |
| `pytest-cov` | Coverage measurement | Generates `coverage.xml` |
| `hypothesis` | Property-based testing | `.hypothesis/` cache |

Sources: [test/requirements.txt:242-255](), [test/requirements.txt:116-117](), [test/requirements.txt:44-47](), [test/requirements.txt:284-285]()

### Frontend Testing: JavaScript Tools

The frontend uses modern JavaScript testing tools integrated with the pnpm monorepo structure.

**Frontend Testing Stack**

```mermaid
graph TB
    subgraph "Unit Testing"
        vitest["vitest<br/>(*.test.ts files)"]
    end
    
    subgraph "E2E Testing"
        playwright["playwright<br/>(js/spa/test/*.spec.ts)"]
        playwright_browsers["chromium + firefox<br/>(installed browsers)"]
    end
    
    subgraph "Visual Testing"
        storybook["storybook<br/>(*.stories.svelte)"]
        chromatic["chromatic<br/>(visual regression)"]
    end
    
    subgraph "Code Quality"
        prettier["prettier<br/>(pnpm format:write)"]
        typescript["TypeScript<br/>(pnpm ts:check)"]
    end
    
    vitest --> UnitTests["Component unit tests"]
    playwright --> playwright_browsers
    playwright_browsers --> E2ETests["Browser automation tests"]
    storybook --> ComponentStories["Component documentation"]
    storybook --> chromatic
    prettier --> FormattingCheck["Code formatting"]
    typescript --> TypeCheck["Type checking"]
```

| Tool | File Pattern | Purpose |
|------|--------------|---------|
| `vitest` | `*.test.ts` | Unit testing JavaScript components |
| `playwright` | `*.spec.ts` | End-to-end browser testing |
| `storybook` | `*.stories.svelte` | Component stories and visual testing |
| `prettier` | All JS/TS/Svelte | Code formatting |
| `TypeScript` | All TS files | Static type checking |

Sources: [CONTRIBUTING.md:251-256](), [CONTRIBUTING.md:258-286](), [CONTRIBUTING.md:287-292](), [js/README.md:59-99]()

## Development Scripts and Automation

Gradio provides shell scripts in the `scripts/` directory to automate common development and testing tasks. These scripts are the primary interface for developers working on the codebase.

### Core Development Scripts

**Installation and Setup Scripts**

```mermaid
graph LR
    subgraph "Installation Scripts"
        install_gradio["scripts/install_gradio.sh"]
        install_test_reqs["scripts/install_test_requirements.sh"]
    end
    
    subgraph "Actions"
        pip_install_e["pip install -e ."]
        pip_install_client["pip install -e client/python"]
        pip_install_test_reqs["pip install -r test/requirements.txt"]
    end
    
    subgraph "Dependencies"
        helpers["scripts/helpers.sh<br/>(pip_required, pnpm_required)"]
    end
    
    install_gradio --> pip_install_e
    install_gradio --> pip_install_client
    install_test_reqs --> pip_install_test_reqs
    
    install_gradio --> helpers
    install_test_reqs --> helpers
```

| Script | Purpose | Key Dependencies |
|--------|---------|------------------|
| `scripts/install_gradio.sh` | Install Gradio in editable mode | `pip` |
| `scripts/install_test_requirements.sh` | Install test dependencies | `pip`, `test/requirements.txt` |
| `scripts/run_frontend.sh` | Start frontend dev server | `pnpm` |
| `scripts/build_frontend.sh` | Build frontend for production | `pnpm` |

Sources: [scripts/install_gradio.sh:1-13](), [scripts/install_test_requirements.sh:1-13](), [scripts/run_frontend.sh:1-11](), [scripts/build_frontend.sh:1-13](), [scripts/helpers.sh:1-90]()

### Code Quality Scripts

**Formatting and Linting Automation**

```mermaid
graph TB
    subgraph "Backend Quality"
        format_backend["scripts/format_backend.sh"]
        lint_backend["scripts/lint_backend.sh"]
    end
    
    subgraph "Frontend Quality"
        format_frontend["scripts/format_frontend.sh"]
    end
    
    subgraph "Tools"
        ruff_check["ruff check --fix"]
        ruff_format["ruff format"]
        type_check["type_check_backend.sh"]
        prettier["pnpm format:write"]
        ts_check["pnpm ts:check"]
    end
    
    format_backend --> ruff_check
    format_backend --> ruff_format
    format_backend --> type_check
    
    lint_backend --> ruff_check
    lint_backend --> ruff_format
    
    format_frontend --> prettier
    format_frontend --> ts_check
```

| Script | Commands | Target Files |
|--------|----------|--------------|
| `scripts/format_backend.sh` | `ruff check --fix`, `ruff format` | `gradio/`, `test/`, `client/` |
| `scripts/lint_backend.sh` | `ruff check`, `ruff format --check` | `gradio/`, `test/`, `client/` |
| `scripts/format_frontend.sh` | `pnpm format:write`, `pnpm ts:check` | `js/**/*.ts`, `js/**/*.svelte` |

Sources: [scripts/format_backend.sh:1-9](), [scripts/lint_backend.sh:1-7](), [scripts/format_frontend.sh:1-12]()

## Test Execution Workflow

The test execution workflow spans local development and continuous integration environments.

### Local Test Execution

**Backend Testing Workflow**

```mermaid
graph LR
    subgraph "Developer Actions"
        CodeChange["Code Change"]
        RunTests["Run Tests Locally"]
    end
    
    subgraph "Test Execution"
        run_backend_tests["scripts/run_backend_tests.sh"]
        pytest_command["python -m pytest test -m 'not flaky'"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>(test/*.py)"]
        IntegrationTests["Integration Tests<br/>(demo apps)"]
        ClientTests["Client Tests<br/>(client/python/test/)"]
    end
    
    CodeChange --> RunTests
    RunTests --> run_backend_tests
    run_backend_tests --> pytest_command
    pytest_command --> UnitTests
    pytest_command --> IntegrationTests
    pytest_command --> ClientTests
```

Sources: [scripts/run_backend_tests.sh:1-7](), [CONTRIBUTING.md:224-250]()

**Frontend Testing Workflow**

```mermaid
graph LR
    subgraph "Developer Actions"
        JSCodeChange["JS/Svelte Change"]
        RunJSTests["Run Frontend Tests"]
    end
    
    subgraph "Test Commands"
        pnpm_test["pnpm test"]
        pnpm_test_browser["pnpm test:browser"]
        pnpm_storybook["pnpm storybook"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>(*.test.ts)"]
        BrowserTests["Browser Tests<br/>(*.spec.ts)"]
        VisualTests["Visual Tests<br/>(*.stories.svelte)"]
    end
    
    JSCodeChange --> RunJSTests
    RunJSTests --> pnpm_test
    RunJSTests --> pnpm_test_browser
    RunJSTests --> pnpm_storybook
    
    pnpm_test --> UnitTests
    pnpm_test_browser --> BrowserTests
    pnpm_storybook --> VisualTests
```

Sources: [CONTRIBUTING.md:251-292](), [js/README.md:89-110]()

## Test Dependencies and Requirements Management

Gradio maintains separate dependency specifications for production code and testing infrastructure.

### Test Requirements Structure

**Dependency Management System**

```mermaid
graph TB
    subgraph "Requirement Files"
        requirements_in["test/requirements.in<br/>(high-level specs)"]
        requirements_txt["test/requirements.txt<br/>(pinned versions)"]
        client_requirements["client/python/test/requirements.txt"]
    end
    
    subgraph "Compilation Process"
        create_test_requirements["scripts/create_test_requirements.sh"]
        uv_pip_compile["uv pip compile"]
    end
    
    subgraph "Installation Process"
        install_test_requirements["scripts/install_test_requirements.sh"]
        pip_install["pip install -r"]
    end
    
    requirements_in --> create_test_requirements
    create_test_requirements --> uv_pip_compile
    uv_pip_compile --> requirements_txt
    
    requirements_txt --> install_test_requirements
    install_test_requirements --> pip_install
```

| File | Purpose | Update Frequency |
|------|---------|------------------|
| `test/requirements.in` | High-level dependencies | When adding new test dependencies |
| `test/requirements.txt` | Compiled, pinned versions | Generated from `.in` file |
| `client/python/test/requirements.txt` | Client-specific test deps | Managed separately |

Sources: [test/requirements.in:1-32](), [test/requirements.txt:1-386](), [scripts/create_test_requirements.sh:1-12](), [scripts/install_test_requirements.sh:1-13]()

### Core Test Dependencies

**Backend Testing Dependencies**

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Core Testing** | `pytest==8.3.4` | Primary test framework |
| **Async Support** | `pytest-asyncio==0.25.3` | Async test execution |
| **Parallel Execution** | `pytest-xdist==3.6.1` | Distributed testing |
| **Coverage** | `coverage==7.6.10`, `pytest-cov==6.0.0` | Code coverage measurement |
| **Property Testing** | `hypothesis==6.124.7` | Property-based testing |
| **HTTP Mocking** | `respx==0.22.0` | Mock HTTP requests |
| **Code Quality** | `ruff==0.12.9` | Linting and formatting |

Sources: [test/requirements.txt:242-255](), [test/requirements.txt:44-47](), [test/requirements.txt:116-117](), [test/requirements.txt:284-285](), [test/requirements.txt:292-294]()

**Testing Support Libraries**

| Category | Packages | Purpose |
|----------|----------|---------|
| **ML Testing** | `torch==2.6.0`, `transformers==4.48.1`, `diffusers==0.32.2` | Model integration testing |
| **Data Testing** | `pandas==2.2.3`, `polars==1.31.0`, `altair==5.5.0` | DataFrame and chart testing |
| **Media Testing** | `Pillow==11.1.0`, `pydub==0.25.1`, `scikit-image==0.25.1` | Image and audio testing |
| **Web Testing** | `fastapi==0.115.7`, `httpx==0.28.1`, `uvicorn==0.34.0` | API endpoint testing |
| **Cloud Testing** | `boto3==1.36.8` | AWS integration testing |

Sources: [test/requirements.txt:337-349](), [test/requirements.txt:200-218](), [test/requirements.txt:68-71](), [test/requirements.txt:23-24]()

## Test Artifact Management

Gradio generates various artifacts during testing that are managed through `.gitignore` patterns to keep the repository clean.

### Ignored Test Artifacts

**Test Artifact Exclusion Patterns**

```mermaid
graph TB
    subgraph "Coverage Artifacts"
        coverage_file[".coverage"]
        coverage_xml["coverage.xml"]
        test_txt["test.txt"]
    end
    
    subgraph "Visual Test Artifacts"
        snapshots["**/snapshots/**/*.png"]
        playwright_report["playwright-report/"]
        test_results["test-results"]
    end
    
    subgraph "Testing Cache"
        hypothesis_dir[".hypothesis"]
    end
    
    subgraph "gitignore"[".gitignore Configuration"]
        patterns["Exclusion Patterns"]
    end
    
    patterns --> coverage_file
    patterns --> coverage_xml
    patterns --> test_txt
    patterns --> snapshots
    patterns --> playwright_report
    patterns --> test_results
    patterns --> hypothesis_dir
```

| Artifact Type | Pattern | Purpose |
|---------------|---------|---------|
| **Coverage Data** | `.coverage`, `coverage.xml` | Test coverage reports |
| **Test Output** | `test.txt` | Test execution logs |
| **Visual Snapshots** | `**/snapshots/**/*.png` | Playwright screenshot comparisons |
| **Test Reports** | `playwright-report/`, `test-results` | E2E test results |
| **Property Test Cache** | `.hypothesis` | Hypothesis test database |

Sources: [.gitignore:38-46]()

## Development Environment Options

Gradio supports multiple development environment configurations to accommodate different workflows and platforms.

### Local Development Setup

Developers can set up Gradio locally using the provided installation scripts. The basic workflow requires:

1. **Python 3.10+** for backend development
2. **Node.js v16.14+** and **pnpm 9.x** for frontend development
3. Running `scripts/install_gradio.sh` to install dependencies
4. Running `scripts/install_test_requirements.sh` for test dependencies

See [Contributing to Gradio](#8.2) for detailed setup instructions.

Sources: [CONTRIBUTING.md:8-12](), [CONTRIBUTING.md:35-105]()

### Dev Container Configuration

Gradio provides a complete dev container configuration for containerized development environments.

**Dev Container Setup**

```mermaid
graph TB
    subgraph "Dev Container Configuration"
        devcontainer_json[".devcontainer/devcontainer.json"]
    end
    
    subgraph "Base Image"
        python_image["mcr.microsoft.com/devcontainers/python:1-3.10"]
    end
    
    subgraph "Features"
        git_feature["Git"]
        node_feature["Node.js + pnpm 9"]
        ffmpeg_feature["FFmpeg"]
    end
    
    subgraph "VS Code Extensions"
        python_ext["Python extensions"]
        prettier_ext["Prettier"]
        svelte_ext["Svelte"]
    end
    
    subgraph "Port Forwarding"
        gradio_port["7860 (Gradio)"]
        dev_port["9876 (Frontend Dev)"]
    end
    
    subgraph "Post-Create Commands"
        install_scripts["Install scripts execution"]
        build_frontend["Frontend build"]
    end
    
    devcontainer_json --> python_image
    devcontainer_json --> git_feature
    devcontainer_json --> node_feature
    devcontainer_json --> ffmpeg_feature
    devcontainer_json --> python_ext
    devcontainer_json --> prettier_ext
    devcontainer_json --> svelte_ext
    devcontainer_json --> gradio_port
    devcontainer_json --> dev_port
    devcontainer_json --> install_scripts
    install_scripts --> build_frontend
```

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Base Image** | `python:1-3.10` | Python 3.10 development environment |
| **Node Version** | `pnpm 9` | Frontend package management |
| **Gradio Port** | `7860` | Backend application |
| **Dev Port** | `9876` | Frontend dev server |
| **CPU** | `4` | Minimum CPU cores |
| **Memory** | `8gb` | Minimum memory |

Sources: [.devcontainer/devcontainer.json:1-44](), [CONTRIBUTING.md:131-150]()

## Code Quality Tools

Gradio uses `ruff` as its primary code quality tool for both linting and formatting Python code.

### Ruff Integration

**Ruff Usage in Scripts**

```mermaid
graph LR
    subgraph "Ruff Commands"
        ruff_check["ruff check<br/>(linting)"]
        ruff_check_fix["ruff check --fix<br/>(auto-fix)"]
        ruff_format["ruff format<br/>(formatting)"]
        ruff_format_check["ruff format --check<br/>(format validation)"]
    end
    
    subgraph "Script Integration"
        format_backend["scripts/format_backend.sh"]
        lint_backend["scripts/lint_backend.sh"]
    end
    
    subgraph "Target Directories"
        gradio_dir["gradio/"]
        test_dir["test/"]
        client_dir["client/"]
    end
    
    format_backend --> ruff_check_fix
    format_backend --> ruff_format
    lint_backend --> ruff_check
    lint_backend --> ruff_format_check
    
    ruff_check_fix --> gradio_dir
    ruff_check_fix --> test_dir
    ruff_check_fix --> client_dir
    ruff_format --> gradio_dir
    ruff_format --> test_dir
    ruff_format --> client_dir
```

| Script | Commands | Purpose |
|--------|----------|---------|
| `scripts/format_backend.sh` | `ruff check --fix`, `ruff format` | Auto-fix and format code |
| `scripts/lint_backend.sh` | `ruff check`, `ruff format --check` | Validate code quality |

Sources: [scripts/format_backend.sh:1-9](), [scripts/lint_backend.sh:1-7](), [test/requirements.txt:292-294]()

### Frontend Code Quality

Frontend code quality is maintained through `prettier` for formatting and TypeScript for type checking.

**Frontend Quality Tools**

```mermaid
graph LR
    subgraph "Frontend Tools"
        prettier["prettier"]
        typescript["TypeScript"]
    end
    
    subgraph "Commands"
        format_write["pnpm format:write"]
        format_check["pnpm format:check"]
        ts_check["pnpm ts:check"]
    end
    
    subgraph "Script"
        format_frontend["scripts/format_frontend.sh"]
    end
    
    format_frontend --> format_write
    format_frontend --> ts_check
    format_write --> prettier
    ts_check --> typescript
```

Sources: [scripts/format_frontend.sh:1-12](), [js/README.md:63-87]()

## Pull Request and CI Workflow

The testing infrastructure integrates with GitHub Actions to provide automated quality checks on all pull requests.

### PR Submission Process

**Pull Request Workflow**

```mermaid
graph TB
    subgraph "Developer Actions"
        MakeChanges["Make Code Changes"]
        FormatCode["Format Code Locally"]
        RunLocalTests["Run Local Tests"]
        SubmitPR["Submit Pull Request"]
    end
    
    subgraph "Formatting Scripts"
        format_backend["scripts/format_backend.sh"]
        format_frontend["scripts/format_frontend.sh"]
    end
    
    subgraph "CI Checks"
        BackendTests["Backend Tests<br/>(pytest)"]
        FrontendTests["Frontend Tests<br/>(vitest)"]
        BrowserTests["Browser Tests<br/>(playwright)"]
        LintChecks["Lint Checks<br/>(ruff)"]
    end
    
    subgraph "Review Process"
        InitialReview["Initial Review Request"]
        MaintainerReview["Maintainer Review"]
        Merge["Merge to main"]
    end
    
    MakeChanges --> FormatCode
    FormatCode --> format_backend
    FormatCode --> format_frontend
    format_backend --> RunLocalTests
    format_frontend --> RunLocalTests
    RunLocalTests --> SubmitPR
    
    SubmitPR --> BackendTests
    SubmitPR --> FrontendTests
    SubmitPR --> BrowserTests
    SubmitPR --> LintChecks
    
    BackendTests --> InitialReview
    FrontendTests --> InitialReview
    BrowserTests --> InitialReview
    LintChecks --> InitialReview
    InitialReview --> MaintainerReview
    MaintainerReview --> Merge
```

Sources: [CONTRIBUTING.md:382-413](), [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

### PR Requirements

Before submitting a pull request, developers should:

1. **Format Code**: Run `scripts/format_backend.sh` and `scripts/format_frontend.sh`
2. **Run Tests**: Execute `scripts/run_backend_tests.sh` locally
3. **Target an Issue**: PRs should address an existing GitHub issue
4. **Request Review**: Tag a maintainer and request initial review
5. **Pass CI Checks**: All automated checks must pass

Sources: [CONTRIBUTING.md:382-413](), [.github/PULL_REQUEST_TEMPLATE.md:14-25]()

## Development Workflow Integration

Testing is integrated into the development workflow through various scripts and processes:

```mermaid
flowchart LR
    subgraph "Development Workflow"
        CodeChanges["Code Changes"]
        LocalTests["Local Tests"]
        Formatting["Code Formatting"]
        PRSubmission["PR Submission"]
        CITests["CI Tests"]
        CodeReview["Code Review"]
        Merge["Merge"]
    end

    CodeChanges --> Formatting
    Formatting --> LocalTests
    LocalTests --> PRSubmission
    PRSubmission --> CITests
    CITests --> CodeReview
    CodeReview --> Merge
```

The typical workflow includes:

1. Making code changes
2. Running formatting: `scripts/format_backend.sh` and `scripts/format_frontend.sh`
3. Running local tests
4. Submitting a pull request
5. Automated CI tests run
6. Code review
7. Merging changes

This integrated approach ensures that code quality is maintained throughout the development process.

Sources: [scripts/format_backend.sh:1-9](), [scripts/format_frontend.sh:1-12](), [scripts/install_gradio.sh:1-13]()

## Best Practices for Testing

When contributing to Gradio, follow these testing best practices:

1. **Write tests for new features**: All new functionality should have corresponding tests
2. **Update golden masters when needed**: If your changes intentionally modify output, update the golden master references
3. **Test edge cases**: Consider boundary conditions and error scenarios
4. **Use appropriate test types**: Choose unit tests for isolated functionality and integration tests for component interactions
5. **Maintain test independence**: Tests should not depend on the state from other tests
6. **Keep tests fast**: Optimize tests to run quickly to facilitate rapid development

Following these practices helps maintain the quality and reliability of the Gradio codebase.

Sources: [test/requirements.txt:1-382](), [scripts/format_backend.sh:1-9]()

## Conclusion

Gradio's comprehensive testing infrastructure ensures the reliability and quality of both the Python backend and JavaScript frontend components. By combining various testing methodologies, automated quality tools, and continuous integration, the project maintains high standards while enabling rapid development.

For information about contributing to Gradio, including detailed development setup instructions, see [Development and Contribution](#8).

---

