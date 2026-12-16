<!-- source: DeepWiki mcp.deepwiki.com · repo matplotlib/matplotlib · page 7 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/workflows/autoclose_comment.yml](.github/workflows/autoclose_comment.yml)
- [.github/workflows/autoclose_schedule.yml](.github/workflows/autoclose_schedule.yml)
- [.github/workflows/cibuildwheel.yml](.github/workflows/cibuildwheel.yml)
- [.github/workflows/circleci.yml](.github/workflows/circleci.yml)
- [.github/workflows/clean_pr.yml](.github/workflows/clean_pr.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/cygwin.yml](.github/workflows/cygwin.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/mypy-stubtest.yml](.github/workflows/mypy-stubtest.yml)
- [.github/workflows/stale-tidy.yml](.github/workflows/stale-tidy.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/wasm.yml](.github/workflows/wasm.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [INSTALL.rst](INSTALL.rst)
- [doc/devel/MEP/MEP13.rst](doc/devel/MEP/MEP13.rst)
- [doc/devel/codespaces.md](doc/devel/codespaces.md)
- [doc/devel/coding_guide.rst](doc/devel/coding_guide.rst)
- [doc/devel/contribute.rst](doc/devel/contribute.rst)
- [doc/devel/development_setup.rst](doc/devel/development_setup.rst)
- [doc/devel/development_workflow.rst](doc/devel/development_workflow.rst)
- [doc/devel/document.rst](doc/devel/document.rst)
- [doc/devel/index.rst](doc/devel/index.rst)
- [doc/devel/pr_guide.rst](doc/devel/pr_guide.rst)
- [doc/devel/release_guide.rst](doc/devel/release_guide.rst)
- [doc/devel/testing.rst](doc/devel/testing.rst)
- [tools/autoclose_prs.py](tools/autoclose_prs.py)
- [tools/gh_api.py](tools/gh_api.py)
- [tools/github_stats.py](tools/github_stats.py)

</details>



This page provides a high-level overview of the documentation, testing, build, and contribution infrastructure that supports Matplotlib development. These systems enable contributors to build the library across multiple platforms, execute robust test suites, compile documentation, and manage releases.

For comprehensive details on each sub-topic, refer to the child pages:
- **Documentation Build System**: [Documentation Build System](#7.1)
- **Testing Infrastructure**: [Testing Infrastructure](#7.2)
- **Build System and CI**: [Build System and CI](#7.3)
- **Contributing and Project Governance**: [Contributing and Project Governance](#7.4)

---

## 7.1 Documentation Build System

Matplotlib's documentation relies on Sphinx, combining narrative documentation in reStructuredText (`doc/**/*.rst`), docstrings parsed via Numpydoc, and example galleries generated via `sphinx-gallery`. The build configuration is defined in `doc/conf.py`, utilizing custom Sphinx extensions for mathematical rendering and plot execution (`matplotlib.sphinxext.plot_directive`) [doc/conf.py:1-200](). 

For full details on Sphinx configuration, custom extensions, gallery generation, and the documentation workflow, see [Documentation Build System](#7.1).

Sources: [doc/conf.py:1-200](), [doc/devel/contribute.rst:93-149]()

---

## 7.2 Testing Infrastructure

Testing in Matplotlib is powered by `pytest` (`doc/devel/testing.rst`), utilizing image comparison testing against baseline images to prevent visual regressions (`lib/matplotlib/testing/compare.py`) [doc/devel/testing.rst:1-100](). Custom fixtures (`matplotlib.testing.conftest.mpl_test_settings`) handle automatic cleanup of test state and `.rcParams` modifications [doc/devel/testing.rst:148-154](). Developers use specialized diagnostic utilities like `tools/visualize_tests.py` and `tools/triage_tests.py` to inspect and accept image comparison outputs [doc/devel/testing.rst:83-99]().

For detailed coverage of pytest fixtures, decorators, baseline images, triage tools, and interactive backend tests, see [Testing Infrastructure](#7.2).

Sources: [doc/devel/testing.rst:1-154]()

---

## 7.3 Build System and CI

Matplotlib uses `meson` and `meson-python` to compile C++ extensions located in `src/` (such as AGG rendering wrappers and FreeType bindings) [doc/devel/coding_guide.rst:112-161](). Binary dependency wraps and vendored sources reside in `extern/`. Continuous integration workflows, defined in `.github/workflows/tests.yml`, `.github/workflows/cibuildwheel.yml`, and `.circleci/config.yml`, execute cross-platform test matrices, static analysis with `clang-tidy`, and multi-architecture wheel builds [.github/workflows/tests.yml:1-110](), [.github/workflows/cibuildwheel.yml:1-108](), [.circleci/config.yml:1-150]().

CI and Build Subsystem Architecture
```mermaid
graph TB
    subgraph "CI Configuration Code Entities"
        tests_yml[".github/workflows/tests.yml"]
        cibuild_yml[".github/workflows/cibuildwheel.yml"]
        circle_yml[".circleci/config.yml"]
        codeql_yml[".github/workflows/codeql-analysis.yml"]
    end
    
    subgraph "Build & Analysis Subsystems"
        meson_build["meson.build / meson-python"]
        agg_extern["extern/agg24-svn/"]
        pytest_runner["pytest Test Matrix"]
        sphinx_builder["sphinx-build / make html"]
    end
    
    tests_yml --> pytest_runner
    cibuild_yml --> meson_build
    circle_yml --> sphinx_builder
    codeql_yml --> agg_extern
```
Sources: [.github/workflows/tests.yml:1-110](), [.github/workflows/cibuildwheel.yml:1-108](), [.circleci/config.yml:1-150](), [.github/workflows/codeql-analysis.yml:1-48]()

For complete details on meson configuration, package wrapping, CI runners, wheel generation, and pre-commit linting, see [Build System and CI](#7.3).

Sources: [.github/workflows/tests.yml:1-110](), [.github/workflows/cibuildwheel.yml:1-108](), [.circleci/config.yml:1-150]()

---

## 7.4 Contributing and Project Governance

Contributing guidelines are organized around PEP8 compliance (enforced via `ruff`), type hint validation (`mypy` and `stubtest`), and a structured feature branch workflow (`doc/devel/development_workflow.rst`) [doc/devel/coding_guide.rst:16-103](), [doc/devel/development_workflow.rst:1-52](). Release procedures, versioning (EffVer), and automated GitHub statistics generation (`tools/github_stats.py`) are maintained in the release guide [doc/devel/release_guide.rst:16-148](). Helper utilities for maintenance and code quality are located in `tools/` [doc/devel/coding_guide.rst:134-161]().

Contributor Tooling and Workflow Code Entities
```mermaid
graph TB
    subgraph "Tooling & Guidelines Code Entities"
        coding_guide["doc/devel/coding_guide.rst"]
        testing_doc["doc/devel/testing.rst"]
        release_guide["doc/devel/release_guide.rst"]
        dev_workflow["doc/devel/development_workflow.rst"]
        github_stats["tools/github_stats.py"]
        clang_tidy["tools/run_clang_tidy.py"]
    end
    
    subgraph "Project Subsystems"
        ruff_linting["Ruff Linting & PEP8"]
        clang_analysis["clang-tidy Analysis"]
        stats_gen["GitHub Statistics Generation"]
        pr_management["Feature Branch Workflow"]
    end
    
    coding_guide --> ruff_linting
    clang_tidy --> clang_analysis
    github_stats --> stats_gen
    dev_workflow --> pr_management
```
Sources: [doc/devel/coding_guide.rst:16-161](), [doc/devel/development_workflow.rst:1-52](), [doc/devel/release_guide.rst:16-148]()

For detailed documentation on the coding standard, pull request processes, release management, project governance, and helper scripts, see [Contributing and Project Governance](#7.4).

Sources: [doc/devel/coding_guide.rst:1-178](), [doc/devel/development_workflow.rst:1-100](), [doc/devel/release_guide.rst:1-150]()

---

