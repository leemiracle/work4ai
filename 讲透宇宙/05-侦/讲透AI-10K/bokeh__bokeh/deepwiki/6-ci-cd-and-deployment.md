<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · page 6 CI/CD and Deployment · fetched 2026-11-19 -->

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/workflows/bokeh-ci.yml](.github/workflows/bokeh-ci.yml)
- [.github/workflows/bokeh-release-build.yml](.github/workflows/bokeh-release-build.yml)
- [.github/workflows/bokeh-release-deploy.yml](.github/workflows/bokeh-release-deploy.yml)
- [.github/workflows/bokehjs-ci.yml](.github/workflows/bokehjs-ci.yml)
- [.github/workflows/bokehjs-test-chromium.yml](.github/workflows/bokehjs-test-chromium.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/composite/build/action.yml](.github/workflows/composite/build/action.yml)
- [.github/workflows/composite/test-setup/action.yml](.github/workflows/composite/test-setup/action.yml)
- [.github/workflows/downstream.yml](.github/workflows/downstream.yml)
- [.github/workflows/lock-threads.yml](.github/workflows/lock-threads.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [conda/environment-build.yml](conda/environment-build.yml)
- [conda/environment-release-deploy.yml](conda/environment-release-deploy.yml)
- [conda/recipe/meta.yaml](conda/recipe/meta.yaml)
- [examples/basic/scatters/markers.py](examples/basic/scatters/markers.py)
- [release/__main__.py](release/__main__.py)
- [release/action.py](release/action.py)
- [release/build.py](release/build.py)
- [release/checks.py](release/checks.py)
- [release/config.py](release/config.py)
- [release/credentials.py](release/credentials.py)
- [release/deploy.py](release/deploy.py)
- [release/enums.py](release/enums.py)
- [release/git.py](release/git.py)
- [release/logger.py](release/logger.py)
- [release/pipeline.py](release/pipeline.py)
- [release/remote.py](release/remote.py)
- [release/stages.py](release/stages.py)
- [release/system.py](release/system.py)
- [release/ui.py](release/ui.py)
- [scripts/ci/build_conda_package.sh](scripts/ci/build_conda_package.sh)
- [scripts/ci/install_downstream_packages.sh](scripts/ci/install_downstream_packages.sh)
- [scripts/ci/run_downstream_tests.sh](scripts/ci/run_downstream_tests.sh)
- [setup.py](setup.py)
- [src/bokeh/ext.py](src/bokeh/ext.py)
- [src/bokeh/transform.py](src/bokeh/transform.py)
- [tests/unit/bokeh/test_transform.py](tests/unit/bokeh/test_transform.py)
- [tests/unit/bokeh/util/test_version.py](tests/unit/bokeh/util/test_version.py)

</details>



This page provides a comprehensive overview of Bokeh's Continuous Integration (CI), Continuous Deployment (CD), and release processes. It describes the automated workflows used to test, build, and deploy Bokeh to various distribution channels. For information about the build system specifically, see [Build System](#2.1).

## Overview of Bokeh's CI/CD Pipeline

Bokeh uses GitHub Actions for continuous integration and deployment. The CI/CD system runs on every pull request and push to protected branches, executing a comprehensive test suite across multiple platforms and Python versions. The system is organized into distinct workflows for different purposes: testing Python code, testing BokehJS, building packages, and deploying releases.

```mermaid
flowchart TB
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to main/branch"]
        Manual["Manual Workflow Dispatch"]
    end

    subgraph "CI Process"
        Build["Build Step"]
        CodeCheck["Codebase Checks"]
        UnitTest["Unit Tests"]
        MinDeps["Minimal Dependencies Tests"]
        Examples["Examples Tests"]
        BokehJS["BokehJS Tests"]
        Docs["Documentation Build"]
    end

    subgraph "Release Process"
        ReleaseBuild["Release Build"]
        ReleaseDeploy["Release Deploy"]
    end

    subgraph "Deployment Targets"
        PyPI["PyPI Package"]
        NPM["NPM Package"]
        Conda["Conda Package"]
        DocSite["Documentation Site"]
    end

    PR --> Build
    Push --> Build
    Manual --> ReleaseBuild

    Build --> CodeCheck
    Build --> UnitTest
    Build --> MinDeps
    Build --> Examples
    Build --> BokehJS
    Build --> Docs

    ReleaseBuild --> ReleaseDeploy

    ReleaseDeploy --> PyPI
    ReleaseDeploy --> NPM
    ReleaseDeploy --> Conda
    ReleaseDeploy --> DocSite
```

Sources: [.github/workflows/bokeh-ci.yml:1-254](), [.github/workflows/bokehjs-ci.yml:1-126](), [.github/workflows/bokeh-release-build.yml:1-72](), [.github/workflows/bokeh-release-deploy.yml:1-64]()

## Testing Infrastructure

Bokeh's testing infrastructure uses multiple test frameworks and tools:

**Python Testing**
- `pytest` for unit and integration tests ([tests/unit/]()), [tests/codebase/]())
- `mypy` for type checking ([.github/workflows/bokeh-ci.yml:62-64]())
- `ruff` for code quality ([tests/codebase/test_code_quality.py:36-48]())
- Selenium with ChromeDriver for browser-based tests

**JavaScript Testing**
- Custom testing framework in `bokehjs/test/` requiring Chrome/Chromium
- Unit tests ([bokehjs/test/unit/]())
- Integration tests with visual regression ([bokehjs/test/integration/]())
- Baseline comparison using `.blf` and `.png` files ([bokehjs/test/baselines/]())

**Test Environments**
The CI uses conda environments defined in [conda/environment-test-*.yml]() files for different Python versions (3.10, 3.11, 3.12, 3.13) and a minimal dependencies environment ([conda/environment-test-minimal-deps.yml]()).

Sources: [docs/bokeh/source/docs/dev_guide/testing.rst:1-493](), [.github/workflows/bokeh-ci.yml:1-254](), [.github/workflows/bokehjs-ci.yml:1-126]()

## GitHub Actions Workflows

### Main CI Workflow (bokeh-ci.yml)

The primary CI workflow runs on pull requests and pushes to `main` or `branch-*` branches. It orchestrates multiple test jobs that run in parallel after a successful build.

```mermaid
flowchart TB
    subgraph "bokeh-ci.yml"
        build["build job<br/>(composite/build/action.yml)"]
        codebase["codebase job<br/>(pytest tests/codebase, mypy)"]
        examples["examples job<br/>(pytest tests/test_examples.py)"]
        unit["unit-test job<br/>(pytest tests/unit)"]
        minimal["minimal-deps job<br/>(environment-test-minimal-deps.yml)"]
        docs["documentation job<br/>(scripts/ci/build_docs.sh)"]
    end

    build --> codebase
    build --> examples
    build --> unit
    build --> minimal
    build --> docs

    subgraph "unit-test matrix"
        os["ubuntu-24.04, macos-latest, windows-latest"]
        py["Python 3.10, 3.11, 3.12, 3.13"]
    end

    unit --- os
    unit --- py
```

**Job Descriptions:**

| Job | Command/Script | Environment File | Description |
|-----|----------------|------------------|-------------|
| build | `composite/build/action.yml` | `environment-build.yml` | Builds wheel and bokehjs packages |
| codebase | `pytest tests/codebase`, `mypy` | `environment-test-3.10.yml` | Runs code quality checks |
| examples | `pytest tests/test_examples.py` | `environment-test-3.10.yml` | Tests examples with headless Chrome |
| unit-test | `pytest tests/unit` | `environment-test-{3.10-3.13}.yml` | Runs unit tests across platforms |
| minimal-deps | `pytest tests/unit` | `environment-test-minimal-deps.yml` | Tests with minimal dependencies |
| documentation | `scripts/ci/build_docs.sh` | `environment-test-3.10.yml` | Builds documentation |

Sources: [.github/workflows/bokeh-ci.yml:1-254](), [.github/workflows/composite/build/action.yml:1-72]()

### BokehJS CI Workflow (bokehjs-ci.yml)

A separate workflow tests the JavaScript components independently across platforms:

```mermaid
flowchart TB
    subgraph "bokehjs-ci.yml"
        direction TB
        checkout["actions/checkout@v4"]
        setup["actions/setup-node@v4<br/>(Node 20.x)"]
        npm_upgrade["npm install --location=global npm"]
        chromium["Install chromium<br/>(Linux only, version 118.0.5993.88)"]
        deps["npm ci --no-progress<br/>(bokehjs/)"]
        build["node make build<br/>(bokehjs/)"]
        test["node make test<br/>(bokehjs/)"]
        lint["node make lint<br/>(bokehjs/)"]
        status["git status check<br/>(bokehjs/test/baselines)"]
    end

    checkout --> setup --> npm_upgrade --> chromium --> deps
    deps --> build --> test
    build --> lint --> status
```

**Key Steps:**
- Runs on `ubuntu-24.04`, `macos-latest`, and `windows-latest`
- Uses Node.js 20.x with globally upgraded npm
- Installs specific Chromium version on Linux ([CHROME_VER: "118.0.5993.88"]())
- Executes `npm ci` to install dependencies from `package-lock.json`
- Builds BokehJS with `node make build`
- Runs tests with `node make test` (Linux only due to platform-specific issues)
- Lints with ESLint via `node make lint`
- Verifies no untracked changes in baselines

Sources: [.github/workflows/bokehjs-ci.yml:1-126]()

### Additional CI Workflows

**CodeQL Security Analysis** ([codeql-analysis.yml]())
- Runs on pushes to `main`, `branch-*`, `future` branches
- Analyzes both JavaScript and Python code for security vulnerabilities
- Uses configuration from [.github/codeql/codeql-config.yml]()

**Downstream Dependency Testing** ([downstream.yml]())
- Runs weekly or on manual dispatch
- Tests compatibility with downstream packages that depend on Bokeh
- Installs and tests packages via [scripts/ci/install_downstream_packages.sh]() and [scripts/ci/run_downstream_tests.sh]()

**Chromium Version Testing** ([bokehjs-test-chromium.yml]())
- Tests BokehJS against different Chromium channels (stable, beta, candidate, edge)
- Runs weekly on Wednesdays before team meetings
- Helps catch compatibility issues with upcoming browser versions

Sources: [.github/workflows/codeql-analysis.yml:1-48](), [.github/workflows/downstream.yml:1-49](), [.github/workflows/bokehjs-test-chromium.yml:1-119]()

## Build Process

The build process is implemented as a composite GitHub Action ([composite/build/action.yml]()) that ensures consistent builds across all workflows.

Build Process Steps (composite/build/action.yml)
```mermaid
flowchart TB
    subgraph "composite/build/action.yml"
        direction TB
        setup["conda-incubator/setup-miniconda@v3<br/>(environment-build.yml)"]
        libmamba["Install libmamba solver<br/>(conda install conda-libmamba-solver)"]
        nodeModules["scripts/ci/install_node_modules.sh<br/>(npm ci in bokehjs/)"]
        buildJS["node make build<br/>(bokehjs/)"]
        buildPip["python -m build .<br/>(BOKEHJS_ACTION=install)"]
        verifyPip["scripts/ci/verify_pip_install_*.sh<br/>(sdist, wheel tests)"]
        buildConda["scripts/ci/build_conda_package.sh<br/>(conda build conda/recipe)"]
        verifyConda["scripts/ci/verify_conda_install.sh"]
        upload["actions/upload-artifact@v4<br/>(wheel-package, bokehjs-package)"]
    end

    setup --> libmamba --> nodeModules --> buildJS --> buildPip
    buildPip --> verifyPip --> buildConda --> verifyConda --> upload
```

**Key Build Scripts:**
- [scripts/ci/install_node_modules.sh]() - Installs npm dependencies
- [scripts/ci/build_conda_package.sh]() - Builds conda package with `conda build`
- [scripts/ci/verify_pip_install_from_sdist.sh]() - Tests pip install from source distribution
- [scripts/ci/verify_pip_install_using_sdist.sh]() - Tests pip install using sdist
- [scripts/ci/verify_pip_install_using_wheel.sh]() - Tests pip install using wheel
- [scripts/ci/verify_conda_install.sh]() - Tests conda install

**Environment Variables:**
- `BOKEHJS_ACTION=install` - Tells `setup.py` to use pre-built BokehJS instead of building

Sources: [.github/workflows/composite/build/action.yml:1-72](), [scripts/ci/build_conda_package.sh:1-10]()

### Test Setup Process

After the build job completes, test jobs use a test-setup composite action to prepare their environment:

Test Setup Steps (composite/test-setup/action.yml)
```mermaid
flowchart TB
    subgraph "composite/test-setup/action.yml"
        direction TB
        miniconda["conda-incubator/setup-miniconda@v3"]
        libmamba["Install libmamba solver"]
        update["conda env update -f environment-test-*.yml"]
        download_wheel["actions/download-artifact@v4<br/>(wheel-package)"]
        install_wheel["pip install dist/bokeh-*.whl"]
        download_js["actions/download-artifact@v4<br/>(bokehjs-package)"]
        symlink["ln -s bokeh-bokehjs-*.tgz bokeh-bokehjs.tgz"]
        npm_upgrade["npm install --location=global npm"]
        node_modules["scripts/ci/install_node_modules.sh<br/>(if source-tree=keep)"]
        delete_src["rm -rf src/bokeh<br/>(if source-tree=delete)"]
    end

    miniconda --> libmamba --> update --> download_wheel --> install_wheel
    install_wheel --> download_js --> symlink --> npm_upgrade --> node_modules
    install_wheel --> download_js --> symlink --> npm_upgrade --> delete_src
```

**Parameters:**
- `test-env` - Specifies which environment file to use (e.g., "3.10", "minimal-deps")
- `source-tree` - Whether to keep or delete source tree ("keep" or "delete")

Sources: [.github/workflows/composite/test-setup/action.yml:1-80]()

### Build Artifacts

| Artifact | Path | Description | Used By |
|----------|------|-------------|---------|
| wheel-package | `dist/bokeh-*-py3-none-any.whl` | Python wheel | Test jobs, PyPI deployment |
| bokehjs-package | `bokehjs/build/dist/bokeh-bokehjs-*.tgz` | npm package | Test jobs, npm deployment |
| docs-html | `docs/bokeh/docs-html.tgz` | Documentation | Documentation deployment |
| bokehjs-report | `bokehjs-report/` | Visual test results | Test review |
| examples-report | `examples-report/` | Examples screenshots | Test review |

Sources: [.github/workflows/composite/build/action.yml:62-71](), [.github/workflows/bokeh-ci.yml:115-253]()

## Build System Integration

Bokeh's build system coordinates Python packaging with BokehJS compilation. The [setup.py]() file includes custom build commands that handle this integration.

**Key Functions:**
- `build_or_install_bokehjs()` ([setup.py:48-89]()) - Main entry point that decides whether to build or install BokehJS
- `build_js()` ([setup.py:91-104]()) - Builds BokehJS using `node make build`
- `install_js()` ([setup.py:106-122]()) - Installs pre-built BokehJS from tarball
- `check_tags()` ([setup.py:159-178]()) - Validates git tags for proper versioning

**Environment Variables:**
- `BOKEHJS_ACTION` - Controls BokehJS handling:
  - `"build"` - Build from source
  - `"install"` - Use pre-built tarball
  - Not set - Auto-detect based on whether running from git or sdist

**Custom setuptools Commands:**
- `Build` class - Extends `build` command to include BokehJS
- `EditableWheel` class - Handles editable installs (`pip install -e .`)
- `Sdist` class - Ensures BokehJS is included in source distributions

Sources: [setup.py:48-178]()

## Release Process

Bokeh's release process uses two manually-triggered workflows: `bokeh-release-build.yml` and `bokeh-release-deploy.yml`. Both workflows include authorization checks to ensure only release managers can trigger them.

### Release Build Workflow (bokeh-release-build.yml)

Release Build Authorization and Execution
```mermaid
flowchart TB
    subgraph "bokeh-release-build.yml"
        direction TB
        trigger["workflow_dispatch<br/>(version input)"]
        auth["tspascoal/get-user-teams-membership@v3<br/>(team: release-manager, GH_TOKEN)"]
        
        auth_check{"isTeamMember?"}
        
        setup["conda-incubator/setup-miniconda@v3<br/>(environment-release-build.yml)"]
        build["python -m release build $BOKEH_VERSION"]
        
        trigger --> auth --> auth_check
        auth_check -->|true| setup --> build
        auth_check -->|false| fail["Exit 1: Not authorized"]
    end
```

**Required Secrets:**
- `GH_TOKEN` - GitHub token for team membership check
- `AWS_SECRET_ACCESS_KEY`, `AWS_ACCESS_KEY_ID` - For uploading build artifacts
- `GOOGLE_API_KEY` - For building documentation with map examples
- `SLACK_TOKEN` - For build notifications

**Environment:**
- Uses [conda/environment-release-build.yml]()
- Runs on `ubuntu-24.04`

Sources: [.github/workflows/bokeh-release-build.yml:1-72]()

### Release Deploy Workflow (bokeh-release-deploy.yml)

Release Deploy Authorization and Execution
```mermaid
flowchart TB
    subgraph "bokeh-release-deploy.yml"
        direction TB
        trigger["workflow_dispatch<br/>(version input)"]
        auth["tspascoal/get-user-teams-membership@v3<br/>(team: release-manager)"]
        
        auth_check{"isTeamMember?"}
        
        setup["conda-incubator/setup-miniconda@v3<br/>(environment-release-deploy.yml)"]
        deploy["python -m release deploy $BOKEH_VERSION"]
        
        targets["PyPI, NPM, Anaconda, Docs Site"]
        
        trigger --> auth --> auth_check
        auth_check -->|true| setup --> deploy --> targets
        auth_check -->|false| fail["Exit 1: Not authorized"]
    end
```

**Required Secrets:**
- `GH_TOKEN` - GitHub token for team membership check
- `ANACONDA_TOKEN` - For uploading to Anaconda.org
- `AWS_SECRET_ACCESS_KEY`, `AWS_ACCESS_KEY_ID` - For uploading to CDN
- `NPM_TOKEN` - For publishing to npm registry
- `PYPI_TOKEN` - For publishing to PyPI
- `SLACK_TOKEN` - For deployment notifications

**Environment:**
- Uses [conda/environment-release-deploy.yml]()
- Runs on `ubuntu-24.04`

Sources: [.github/workflows/bokeh-release-deploy.yml:1-64]()

## Deployment Targets

Bokeh packages are deployed to multiple distribution channels during the release process:

| Target | Package Type | Token/Credential | Source Files |
|--------|-------------|------------------|--------------|
| **PyPI** | Python wheel & sdist | `PYPI_TOKEN` | `dist/bokeh-*.whl`, `dist/bokeh-*.tar.gz` |
| **npm Registry** | JavaScript package | `NPM_TOKEN` | `bokehjs/build/dist/bokeh-bokehjs-*.tgz` |
| **Anaconda.org** | Conda package | `ANACONDA_TOKEN` | Built by `conda build conda/recipe` |
| **CDN** | BokehJS bundles with SRI | AWS credentials | `bokehjs/build/js/*.min.js`, `bokehjs/build/css/*.min.css` |
| **Documentation** | HTML + assets | AWS credentials | `docs/bokeh/docs-html.tgz` |

**CDN Bundle Files:**
- `bokeh-{version}.min.js` - Core BokehJS library
- `bokeh-api-{version}.min.js` - Plotting API
- `bokeh-gl-{version}.min.js` - WebGL rendering
- `bokeh-tables-{version}.min.js` - DataTable widget
- `bokeh-widgets-{version}.min.js` - Interactive widgets
- `bokeh-mathjax-{version}.min.js` - LaTeX support
- Each bundle includes an SRI (Subresource Integrity) hash for security

Sources: [.github/workflows/bokeh-release-deploy.yml:54-63](), [scripts/ci/build_conda_package.sh:1-10]()

## Downstream Testing

The `downstream.yml` workflow runs weekly to test compatibility with packages that depend on Bokeh. This helps catch breaking changes before they affect the ecosystem.

Downstream Testing Workflow
```mermaid
flowchart TB
    subgraph "downstream.yml"
        direction TB
        trigger["workflow_dispatch or<br/>weekly schedule (Wednesday 3pm UTC)"]
        build["build job<br/>(composite/build/action.yml)"]
        setup["test-setup<br/>(environment-downstream.yml)"]
        install["scripts/ci/install_downstream_packages.sh"]
        test["scripts/ci/run_downstream_tests.sh"]
    end
    
    trigger --> build --> setup --> install --> test
    
    subgraph "Tested packages"
        direction LR
        packages["Panel, HoloViews, hvPlot,<br/>GeoViews, Datashader, etc."]
    end
    
    test --> packages
```

**Installation Script** ([scripts/ci/install_downstream_packages.sh]()):
- Installs downstream packages from conda-forge and PyPI
- Uses specific versions or latest releases
- May install from git for development versions

**Test Script** ([scripts/ci/run_downstream_tests.sh]()):
- Runs each package's test suite
- Captures test results and logs
- Reports failures without blocking CI

Sources: [.github/workflows/downstream.yml:1-49]()

## Conda Package Building

Bokeh's conda package is built using a recipe in [conda/recipe/]() that coordinates the Python package with BokehJS bundles.

Conda Package Build Process
```mermaid
flowchart TB
    subgraph "conda build process"
        direction TB
        version["export VERSION from wheel filename"]
        build_cmd["conda build conda/recipe<br/>--no-test --no-anaconda-upload"]
        recipe["meta.yaml uses {{ environ['VERSION'] }}"]
        source["source: path to built wheel"]
        output["conda package in conda-bld/"]
    end
    
    version --> build_cmd --> recipe --> source --> output
```

**Key Points:**
- Version is extracted from the wheel filename: `bokeh-{VERSION}-py3-none-any.whl`
- Recipe uses the pre-built wheel rather than building from source
- BokehJS bundles are included in the wheel
- Conda package is not uploaded during CI (only during release)

Sources: [scripts/ci/build_conda_package.sh:1-10]()

## Versioning

Bokeh's version scheme supports both release and development versions:
- Release versions: `"3.7.0"`, `"3.8.0"`
- Development versions: `"3.6.0.dev3"`, `"3.8.0.dev1"`

Version functions in [src/bokeh/util/version.py]() handle version parsing and validation.

**Packaging Files:**
- [MANIFEST.in]() - Specifies files to include in sdist:
  - BokehJS source code (`bokehjs/src/`, `bokehjs/make/`, etc.)
  - Built BokehJS bundles (`src/bokeh/server/static/js/`, `src/bokeh/server/static/css/`)
  - Templates (`src/bokeh/core/_templates/`, `src/bokeh/server/templates/`)
  - Type stubs (`src/typings/`)

Sources: [MANIFEST.in:1-30]()

## Summary

Bokeh's CI/CD and deployment system provides a robust framework for:

1. Automated testing across multiple platforms and Python versions
2. JavaScript component testing and validation
3. Documentation building and verification
4. Controlled release processes with authorization checks
5. Deployment to multiple distribution channels
6. Downstream dependency testing

This infrastructure enables the Bokeh team to maintain high code quality and reliable release cycles.

---

