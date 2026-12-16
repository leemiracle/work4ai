<!-- source: DeepWiki mcp.deepwiki.com · repo sethblack/python-seo-analyzer · page 6 Development · fetched 2026-11-17 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-push.yml](.github/workflows/docker-build-push.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.gitignore](.gitignore)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



This document covers the development workflow, testing framework, build processes, and code organization for the pyseoanalyzer project. It provides guidelines for contributors and developers who want to extend or modify the codebase.

For information about running tests specifically, see [Testing](#6.1). For build and distribution processes, see [Building and Distribution](#6.2). For setting up a development environment, see [Development Environment](#6.3).

## Development Workflow Overview

The pyseoanalyzer project follows a standard Python development workflow with automated testing, CI/CD pipelines, and multiple distribution channels. The development process centers around the core analysis engine while supporting both Docker and PyPI distribution methods.

### Development File Organization

```mermaid
graph TB
    subgraph "Source Code"
        A["pyseoanalyzer/analyzer.py"]
        B["pyseoanalyzer/website.py"] 
        C["pyseoanalyzer/page.py"]
        D["pyseoanalyzer/llm_analyst.py"]
        E["pyseoanalyzer/"]
    end
    
    subgraph "Testing Framework"
        F["tests/test_analyzer.py"]
        G["tests/test_page.py"]
        H["tests/"]
    end
    
    subgraph "CI/CD Infrastructure"
        I[".github/workflows/docker-build-push.yml"]
        J[".github/workflows/pypi-publish.yml"]
        K[".github/workflows/"]
    end
    
    subgraph "Development Configuration"
        L[".gitignore"]
        M["setup.py"]
        N["requirements.txt"]
        O["Dockerfile"]
    end
    
    subgraph "Distribution Artifacts"
        P["dist/"]
        Q["build/"]
        R["output/"]
    end
    
    A --> F
    C --> G
    I --> O
    J --> M
    L --> P
    L --> Q
    L --> R
    
    classDef source fill:#e1f5fe
    classDef test fill:#f3e5f5
    classDef cicd fill:#fff3e0
    classDef config fill:#e8f5e8
    classDef artifact fill:#fce4ec
    
    class A,B,C,D,E source
    class F,G,H test
    class I,J,K cicd
    class L,M,N,O config
    class P,Q,R artifact
```

**Sources:** [.gitignore:1-59](), [tests/test_analyzer.py:1-200](), [tests/test_page.py:1-44](), [.github/workflows/docker-build-push.yml:1-75](), [.github/workflows/pypi-publish.yml:1-34]()

## Testing Architecture

The project uses `pytest` as the primary testing framework with extensive mocking for external dependencies. Tests are organized to validate core functionality while isolating external dependencies.

### Test Structure and Key Components

```mermaid
graph TB
    subgraph "Test Framework"
        A["pytest"]
        B["unittest.mock"]
        C["MagicMock"]
    end
    
    subgraph "Core Test Files"
        D["test_analyzer.py"]
        E["test_page.py"]
        F["test_website.py"]
    end
    
    subgraph "Test Functions in test_analyzer.py"
        G["test_calc_total_time()"]
        H["test_analyze_basic()"]
        I["test_analyze_duplicates()"]
        J["test_analyze_arguments_passthrough()"]
        K["test_analyze_keyword_filtering()"]
    end
    
    subgraph "Test Functions in test_page.py"
        L["test_page_init()"]
        M["test_analyze()"]
        N["test_analyze_with_llm()"]
    end
    
    subgraph "Mocked Components"
        O["Website"]
        P["Page"]
        Q["create_mock_page()"]
    end
    
    A --> D
    A --> E
    B --> C
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    E --> L
    E --> M
    E --> N
    H --> O
    H --> Q
    I --> O
    J --> O
    K --> O
```

**Sources:** [tests/test_analyzer.py:1-200](), [tests/test_page.py:1-44]()

### Test Coverage Areas

The testing framework covers several critical areas:

| Test Area | Test Files | Key Functions | Purpose |
|-----------|------------|---------------|---------|
| Core Analysis | `test_analyzer.py` | `test_analyze_basic()`, `test_analyze_duplicates()` | Validates main `analyze()` function behavior |
| Timing Functions | `test_analyzer.py` | `test_calc_total_time()` | Tests performance measurement utilities |
| Page Processing | `test_page.py` | `test_analyze()`, `test_analyze_with_llm()` | Tests `Page` class functionality |
| Mock Utilities | `test_analyzer.py` | `create_mock_page()` | Helper functions for test setup |
| Argument Handling | `test_analyzer.py` | `test_analyze_arguments_passthrough()` | Validates parameter passing |
| Keyword Filtering | `test_analyzer.py` | `test_analyze_keyword_filtering()` | Tests keyword extraction logic |

**Sources:** [tests/test_analyzer.py:4-200](), [tests/test_page.py:4-44]()

## Build and Deployment Pipeline

The project uses GitHub Actions for automated building and deployment to both Docker Hub and PyPI. The pipeline supports manual triggering and includes security features like image signing.

### CI/CD Workflow Architecture

```mermaid
graph LR
    subgraph "Triggers"
        A["workflow_dispatch"]
        B["Manual Trigger"]
    end
    
    subgraph "Docker Build Pipeline"
        C["docker-build-push.yml"]
        D["checkout@v4"]
        E["docker/login-action@v3"]
        F["docker/build-push-action@v5"]
        G["cosign signing"]
    end
    
    subgraph "PyPI Build Pipeline"
        H["pypi-publish.yml"]
        I["setup-python@v4"]
        J["python -m build"]
        K["gh-action-pypi-publish@release/v1"]
    end
    
    subgraph "Deployment Targets"
        L["sethblack/python-seo-analyzer"]
        M["PyPI Registry"]
    end
    
    subgraph "Security Features"
        N["cosign-installer@v3.5.0"]
        O["SBOM generation"]
        P["Provenance attestation"]
    end
    
    A --> C
    A --> H
    C --> D
    C --> E
    C --> F
    C --> G
    H --> I
    H --> J
    H --> K
    F --> L
    K --> M
    G --> N
    F --> O
    F --> P
```

**Sources:** [.github/workflows/docker-build-push.yml:1-75](), [.github/workflows/pypi-publish.yml:1-34]()

### Docker Build Configuration

The Docker build workflow includes several advanced features:

- **Image Tagging**: Uses both commit SHA and `latest` tags via `docker/metadata-action@v5` [.github/workflows/docker-build-push.yml:39-48]()
- **Multi-platform Support**: Configured with `docker/setup-buildx-action@v3` [.github/workflows/docker-build-push.yml:34-35]()
- **Security Attestation**: Generates SBOM and provenance data [.github/workflows/docker-build-push.yml:62-64]()
- **Image Signing**: Uses Cosign with ephemeral certificates [.github/workflows/docker-build-push.yml:68-74]()

**Sources:** [.github/workflows/docker-build-push.yml:25-75]()

## Code Organization and Development Standards

### Version Control Configuration

The `.gitignore` file excludes standard Python development artifacts and IDE files:

| Category | Excluded Items | Purpose |
|----------|----------------|---------|
| Virtual Environments | `venv`, `env`, `.env` | Local Python environments |
| IDE Files | `.vscode`, `.idea`, `.project` | Editor configurations |
| Python Artifacts | `*.py[cod]`, `__pycache__` | Compiled bytecode |
| Build Artifacts | `dist`, `build`, `*.egg-info` | Package build outputs |
| Test Results | `.coverage`, `.tox`, `nosetests.xml` | Test execution artifacts |
| Output Directory | `output/` | Analysis results |

**Sources:** [.gitignore:1-59]()

### Mock Testing Strategy

The testing framework employs sophisticated mocking strategies to isolate core functionality:

```python
# Mock Page creation helper
def create_mock_page(url, title, description, word_count, content_hash):
    page = MagicMock()
    page.url = url
    page.content_hash = content_hash
    page.as_dict.return_value = {
        "url": url,
        "title": title,
        "description": description,
        "word_count": word_count,
    }
    return page
```

The `@patch("pyseoanalyzer.analyzer.Website")` decorator is used throughout tests to mock the `Website` class, allowing isolated testing of the `analyze()` function logic [tests/test_analyzer.py:38-39](), [tests/test_analyzer.py:92-93](), [tests/test_analyzer.py:138-139]().

**Sources:** [tests/test_analyzer.py:22-35](), [tests/test_analyzer.py:38-200]()

### Core Development Dependencies

Based on the test imports and workflow configurations, key development dependencies include:

- **Testing**: `pytest`, `unittest.mock`
- **Build Tools**: `build`, `twine` (for PyPI)
- **Container Tools**: Docker, cosign
- **CI/CD**: GitHub Actions workflows

**Sources:** [tests/test_analyzer.py:2-4](), [tests/test_page.py:1](), [.github/workflows/pypi-publish.yml:22-24](), [.github/workflows/docker-build-push.yml:25-35]()

---

