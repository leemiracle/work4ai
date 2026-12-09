<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 14 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [docs/developing/extending.md](docs/developing/extending.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/usage/index.md](docs/usage/index.md)
- [setup.py](setup.py)
- [tests/test_chat.py](tests/test_chat.py)
- [tests/test_chunked_tasks.py](tests/test_chunked_tasks.py)

</details>





This page provides an overview of contribution workflows, test suites, build pipelines, and release management for the NNsight project. As a parent page, it offers a high-level summary of development practices and links to detailed child pages for specific procedures.

For developer setup and contribution workflows, see [Project Setup and Contributing](#14.1). For details on the test suite, see [Testing](#14.2). For release and CI/CD pipelines, see [CI/CD and Publishing](#14.3). For release history and deprecation tracking, see [Version History and Deprecations](#14.4).

Sources: [docs/developing/contributing.md:1-16]()

---

## Development Architecture and Code Entities

The following diagram bridges system development components to their underlying code entities within the repository layout.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Setup["ProjectSetupAndCExtension"]
        TestRunner["TestSuiteAndHarnesses"]
        CICD["CICDWorkflows"]
        Releases["ReleaseManagementAndDeprecations"]
    end
    
    subgraph "CodeEntitySpace"
        CExt["src/nnsight/_c/"]
        PyProject["pyproject.toml"]
        Tests["tests/"]
        Gloo["tests/tp/ & tests/vllm/"]
        Actions[".github/workflows/"]
        Deprecations["src/nnsight/modeling/language.py"]
    end
    
    Setup --> CExt
    Setup --> PyProject
    TestRunner --> Tests
    TestRunner --> Gloo
    CICD --> Actions
    Releases --> Deprecations

    style Setup fill:none
    style TestRunner fill:none
    style CICD fill:none
    style Releases fill:none
    style CExt fill:none
    style PyProject fill:none
    style Tests fill:none
    style Gloo fill:none
    style Actions fill:none
    style Deprecations fill:none
```

Sources: [docs/developing/contributing.md:1-80]()

---

## Contribution and Testing Lifecycle

The following diagram bridges testing and contribution tasks to their corresponding files and directories in the repository.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        StyleCheck["HouseStyleCheck"]
        OfflineTest["OfflineCpuTestSuite"]
        ModuleTest["TargetedModuleTests"]
    end
    
    subgraph "CodeEntitySpace"
        StyleDoc["STYLE.md"]
        PytestRoot["tests/"]
        SubTests["tests/test_tracing.py"]
    end
    
    StyleCheck --> StyleDoc
    OfflineTest --> PytestRoot
    ModuleTest --> SubTests

    style StyleCheck fill:none
    style OfflineTest fill:none
    style ModuleTest fill:none
    style StyleDoc fill:none
    style PytestRoot fill:none
    style SubTests fill:none
```

Sources: [docs/developing/contributing.md:17-103]()

---

## Project Setup and Contributing

Setting up a development environment requires a Python 3.10+ installation [docs/developing/contributing.md:10-10], PyTorch [docs/developing/contributing.md:11-11], and Git with a C compiler for the optional `.save()` mount extension [docs/developing/contributing.md:12-14]. Developers clone the repository and install the package in editable mode with development extras using `pip install -e ".[dev]"` [docs/developing/contributing.md:17-23]. This command includes the test toolchain (pytest) and extra runtimes like `diffusers`, `pillow`, and `accelerate` [docs/developing/contributing.md:25-27]. The optional C extension located in `src/nnsight/_c/` provides performance optimizations for `.save()` operations, with a graceful fallback to `nnsight.save(value)` if compilation fails [setup.py:1-7].

Code contributions should adhere to the house style guidelines detailed in `STYLE.md` [docs/developing/contributing.md:94-98]. Pull requests are submitted against the `dev` branch, and commit messages should follow an `area: summary` format (e.g., `tracing: ...`, `docs: ...`) [docs/developing/contributing.md:111-113].

For details, see [Project Setup and Contributing](#14.1).

Sources: [docs/developing/contributing.md:8-29](), [docs/developing/contributing.md:94-98](), [docs/developing/contributing.md:111-113](), [setup.py:1-7]()

---

## Testing

The test suite is organized within the `tests/` directory [docs/developing/testing.md:1-1], with subdirectories for specific functionalities like `tests/vllm/` and `tests/tp/` [docs/developing/testing.md:1-1]. Tests are executed using `pytest` [docs/developing/testing.md:1-1]. Many tests download small models from the HuggingFace Hub on first run, which are then cached [docs/developing/testing.md:1-1]. CPU-only runs are supported by setting `CUDA_VISIBLE_DEVICES=""` and ignoring GPU-dependent tests like those in `tests/vllm/` [docs/developing/testing.md:1-1]. The `diffusers` tests use `pytest.importorskip("diffusers")` to skip cleanly if the dependency is not installed [docs/developing/testing.md:1-1].

The GitHub Actions workflow for tests (`.github/workflows/python-app.yml`) runs the test suite on CPU across Python versions 3.10, 3.12, and 3.14 [.github/workflows/python-app.yml:23-24]. It caches HuggingFace models to speed up subsequent runs [.github/workflows/python-app.yml:36-42]. The workflow explicitly ignores the `tests/vllm` suite as it requires a GPU [.github/workflows/python-app.yml:60-60]. The `tests/tp` directory, which includes `test_cpu_gloo.py`, is no longer ignored, allowing CPU-based tensor parallelism tests to run [.github/workflows/python-app.yml:62-65].

For details, see [Testing](#14.2).

Sources: [docs/developing/testing.md:1-1](), [.github/workflows/python-app.yml:23-24](), [.github/workflows/python-app.yml:36-42](), [.github/workflows/python-app.yml:60-60](), [.github/workflows/python-app.yml:62-65]()

---

## CI/CD and Publishing

CI/CD automation is managed through GitHub Actions workflows, which are defined in the `.github/workflows/` directory. These workflows are triggered on every pull request and on pushes to the `main` and `dev` branches [.github/workflows/python-app.yml:9-9]. They perform validation, linting, and testing checks across various Python environments. Automated package publishing to PyPI is handled upon the creation of git release tags. Packaging configuration is managed via `pyproject.toml`.

For details, see [CI/CD and Publishing](#14.3).

Sources: [.github/workflows/python-app.yml:9-9]()

---

## Version History and Deprecations

NNsight maintains a deprecation policy to ensure backward compatibility. Deprecated classes and aliases, such as `LanguageModel` and `VisionLanguageModel` (which are deprecated aliases for `TransformersModel` [docs/developing/contributing.md:74-75]), are located in `src/nnsight/modeling/language.py` and `src/nnsight/modeling/vlm.py` respectively. These deprecated entities emit `NNsightDeprecationWarning` notifications to inform users of upcoming changes. Release notes track all breaking changes, API additions, and bug fixes, providing a comprehensive history of the project's evolution.

For details, see [Version History and Deprecations](#14.4).

Sources: [docs/developing/contributing.md:74-75]()

---

