<!-- source: DeepWiki mcp.deepwiki.com · repo argilla-io/distilabel · page 9 Development and Documentation · fetched 2026-11-28 -->

# Development and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/docs-pr-close.yml](.github/workflows/docs-pr-close.yml)
- [.github/workflows/docs-pr.yml](.github/workflows/docs-pr.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/scripts/gen_ref_pages.py](docs/scripts/gen_ref_pages.py)
- [docs/sections/community/index.md](docs/sections/community/index.md)
- [docs/sections/how_to_guides/advanced/scaling_with_ray.md](docs/sections/how_to_guides/advanced/scaling_with_ray.md)
- [docs/sections/how_to_guides/basic/llm/index.md](docs/sections/how_to_guides/basic/llm/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/install_dependencies.sh](scripts/install_dependencies.sh)
- [scripts/install_docs_dependencies.sh](scripts/install_docs_dependencies.sh)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_ray_pipeline.py](tests/integration/test_ray_pipeline.py)
- [tests/unit/pipeline/test_ray.py](tests/unit/pipeline/test_ray.py)

</details>



This document covers the development workflow for the distilabel project, including testing infrastructure, continuous integration and deployment pipelines, documentation generation system, and contribution guidelines. For information about using distilabel pipelines in production, see [Pipelines](#3). For details on creating custom components, see [Steps](#4) and [Tasks](#5).

## Development Environment Setup

The distilabel project uses a Python-based development environment with dependencies managed through `pip` and `uv` for faster installation. The project supports Python 3.9 through 3.12 as specified in [pyproject.toml:16-19]().

### Installation Process

The development environment installation is automated through [scripts/install_dependencies.sh:1-18](). This script:

1. Installs the `uv` package manager for faster dependency resolution
2. Installs distilabel in editable mode with all optional dependencies except Ray (on Python 3.12)
3. Installs vLLM CPU version via [scripts/install_cpu_vllm.sh]()
4. Installs development and testing dependencies

Core dependencies are defined in [pyproject.toml:23-42]() and include:
- **datasets** (≥2.16.0) - Hugging Face datasets library
- **httpx** - HTTP client for API integrations
- **Jinja2** - Template engine for prompt formatting
- **multiprocess** - Parallel processing capabilities
- **pydantic** (≥2.0) - Data validation
- **networkx** - DAG management
- **orjson** - Fast JSON serialization

Optional dependencies are organized by feature in [pyproject.toml:76-108]():
- **LLM providers**: `anthropic`, `cohere`, `groq`, `openai`, `mistralai`, `vertexai`, `ollama`
- **Local inference**: `hf-transformers`, `vllm`, `llama-cpp`, `mlx`
- **Structured generation**: `outlines`, `instructor`
- **Scaling**: `ray`
- **Data processing**: `sentence-transformers`, `faiss-cpu/gpu`, `text-clustering`, `minhash`

**Development Dependencies** [pyproject.toml:52]():
- **ruff** (0.8.1) - Fast Python linter and formatter
- **pre-commit** (≥3.5.0) - Git pre-commit hooks

**Sources**: [pyproject.toml:1-129](), [scripts/install_dependencies.sh:1-18]()

## Testing Infrastructure

The distilabel testing infrastructure is organized into unit tests and integration tests, with specialized fixtures for handling different Python versions and external dependencies like Ray.

### Test Organization

```mermaid
graph TD
    Tests["tests/"] --> UnitTests["tests/unit/"]
    Tests --> IntegrationTests["tests/integration/"]
    Tests --> Conftest["tests/conftest.py"]
    
    UnitTests --> UnitPipeline["tests/unit/pipeline/"]
    UnitTests --> UnitSteps["tests/unit/steps/"]
    UnitTests --> UnitLLMs["tests/unit/models/"]
    
    IntegrationTests --> IntRay["tests/integration/test_ray_pipeline.py"]
    
    Conftest --> VersionSkip["skip_python_versions marker"]
    
    UnitPipeline --> TestRay["test_ray.py"]
    TestRay --> Fixtures["ray_test_cluster fixture"]
    
    PyTest["pytest"] --> Configuration["pytest.ini_options"]
    Configuration --> TestPaths["testpaths = tests"]
```

**Test Types**:

1. **Unit Tests** [Makefile:15-17](): Execute with `make unit-tests`, running `pytest tests/unit`
2. **Integration Tests** [Makefile:19-21](): Execute with `make integration-tests`, running `pytest tests/integration`

**Test Dependencies** [pyproject.toml:68-74]():
- `pytest` (≥7.4.0) - Testing framework
- `pytest-asyncio` - Async test support
- `nest-asyncio` - Nested async loop support
- `pytest-timeout` - Test timeout management
- `pytest-codspeed` - Performance benchmarking

### Python Version Handling

The test suite includes a custom pytest marker for skipping tests on specific Python versions, defined in [tests/conftest.py:25-40]():

```python
def pytest_configure(config: "Config") -> None:
    config.addinivalue_line(
        "markers",
        "skip_python_versions(versions): mark test to be skipped on specified Python versions",
    )
```

This marker is used extensively in Ray-related tests, as Ray support is limited on Python 3.12. Example usage in [tests/unit/pipeline/test_ray.py:49-50]():

```python
@pytest.mark.skip_python_versions(["3.12"])
@pytest.mark.usefixtures("ray_test_cluster")
class TestRayPipeline:
    ...
```

### Ray Test Infrastructure

For testing distributed Ray pipelines, a specialized fixture creates a local Ray cluster in [tests/unit/pipeline/test_ray.py:28-46]():

```python
@pytest.fixture
def ray_test_cluster() -> Generator[None, None, None]:
    import ray
    from ray.cluster_utils import Cluster
    
    cluster = Cluster(
        initialize_head=True,
        head_node_args={"num_cpus": 8},
    )
    for _ in range(3):
        cluster.add_node(num_gpus=8)
    
    ray.init(address=cluster.address)
    yield
    ray.shutdown()
```

This fixture creates a 4-node Ray cluster (1 head + 3 workers) with 8 GPUs per node for testing distributed execution and GPU placement strategies.

**Sources**: [tests/conftest.py:1-41](), [tests/unit/pipeline/test_ray.py:1-164](), [tests/integration/test_ray_pipeline.py:1-182](), [Makefile:1-22](), [pyproject.toml:68-74](), [pyproject.toml:127-128]()

## Linting and Formatting

The project uses **ruff** for both linting and formatting, providing fast Python code quality checks.

### Ruff Configuration

Configuration is defined in [pyproject.toml:118-125]():

- **Line length**: 88 characters
- **Excluded directories**: `docs/`
- **Selected rule sets**: E (pycodestyle errors), W (pycodestyle warnings), F (Pyflakes), I (isort), C (complexity), B (flake8-bugbear)
- **Ignored rules**: E501 (line too long), B905 (strict zip), B008 (function calls in argument defaults)
- **Extended selection**: RUF022 (unsorted `__all__`)

### Makefile Commands

Development tasks are automated through [Makefile:1-22]():

```makefile
sources = src/distilabel tests

.PHONY: format
format:
    ruff --version
    ruff check --fix $(sources)
    ruff format $(sources)

.PHONY: lint
lint:
    ruff --version
    ruff check $(sources)
    ruff format --check $(sources)
```

- `make format`: Auto-fixes linting issues and formats code
- `make lint`: Checks for linting and formatting issues without modifying files

### Pre-commit Integration

Pre-commit hooks are configured through the `pre-commit` dependency [pyproject.toml:52](), ensuring code quality checks run before commits.

**Sources**: [pyproject.toml:118-125](), [Makefile:1-22](), [pyproject.toml:52]()

## CI/CD Pipelines

The distilabel project uses GitHub Actions for continuous integration and deployment, with separate workflows for testing, benchmarking, and documentation.

### CI/CD Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["Push to main/develop"]
        PullRequest["Pull Request opened/sync"]
        TagPush["Tag push"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Test Workflow (.github/workflows/test.yml)"
        TestJob["test job"]
        MatrixPython["Python 3.9-3.12 matrix"]
        SetupPython["Setup Python"]
        CacheDeps["Cache dependencies"]
        InstallDeps["install_dependencies.sh"]
        Lint["make lint"]
        UnitTests["make unit-tests"]
        IntegrationTests["make integration-tests"]
        
        TestJob --> MatrixPython
        MatrixPython --> SetupPython
        SetupPython --> CacheDeps
        CacheDeps --> InstallDeps
        InstallDeps --> Lint
        Lint --> UnitTests
        UnitTests --> IntegrationTests
    end
    
    subgraph "Benchmark Workflow (.github/workflows/codspeed.yml)"
        BenchJob["benchmarks job"]
        SetupPython2["Setup Python 3.12"]
        InstallDeps2["install_dependencies.sh"]
        CodSpeed["CodSpeed Action"]
        
        BenchJob --> SetupPython2
        SetupPython2 --> InstallDeps2
        InstallDeps2 --> CodSpeed
    end
    
    subgraph "Documentation Workflows"
        DocsMain[".github/workflows/docs.yml"]
        DocsPR[".github/workflows/docs-pr.yml"]
        DocsCleanup[".github/workflows/docs-pr-close.yml"]
        
        DocsMain --> MikeDeploy["mike deploy"]
        DocsPR --> MikePR["mike deploy pr-N"]
        DocsCleanup --> MikeDelete["mike delete pr-N"]
    end
    
    PushMain --> TestJob
    PushMain --> DocsMain
    PullRequest --> TestJob
    PullRequest --> BenchJob
    PullRequest --> DocsPR
    TagPush --> DocsMain
    Manual -.tmate session.-> TestJob
    
    PullRequest -.close.-> DocsCleanup
```

### Test Workflow

The main testing workflow [.github/workflows/test.yml:1-67]() runs on:
- Pushes to `main` or `develop` branches
- Pull request events (opened, synchronized)
- Manual dispatch with optional tmate debugging session

**Test Matrix** [.github/workflows/test.yml:26-29]():
Tests run across Python versions 3.9, 3.10, 3.11, and 3.12 in parallel with `fail-fast: false` to ensure all versions are tested even if one fails.

**Caching Strategy** [.github/workflows/test.yml:43-47]():
Dependencies are cached using a composite key:
```
${{ runner.os }}-python-${{ env.pythonLocation }}-${{ hashFiles('pyproject.toml') }}-test-v00
```
This ensures cache invalidation when dependencies change while maintaining fast CI runs.

**Test Steps**:
1. Checkout repository
2. Setup Python with specified version
3. Restore or create dependency cache
4. Install dependencies via [scripts/install_dependencies.sh]()
5. Run `make lint` to check code quality
6. Run `make unit-tests` for unit tests
7. Run `make integration-tests` for integration tests

### Benchmarking Workflow

The [.github/workflows/codspeed.yml:1-44]() workflow uses CodSpeed for performance tracking:
- Runs on pushes to `main`/`develop` and pull requests
- Uses Python 3.12
- Executes `pytest tests/ --codspeed` to capture performance metrics
- Tracks performance regressions across commits

### Concurrency Control

All CI workflows use concurrency groups to prevent redundant runs [.github/workflows/test.yml:19-21]():
```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
```

This cancels in-progress runs when new commits are pushed to the same PR or branch, saving CI resources.

**Sources**: [.github/workflows/test.yml:1-67](), [.github/workflows/codspeed.yml:1-44]()

## Documentation System

The distilabel documentation is built with MkDocs Material, using automated API reference generation and versioning with Mike.

### Documentation Architecture

```mermaid
graph TB
    subgraph "Documentation Source"
        DocsDir["docs/"]
        MkdocsYml["mkdocs.yml"]
        Sections["docs/sections/"]
        Scripts["docs/scripts/"]
        
        Scripts --> GenRefPages["gen_ref_pages.py"]
        Scripts --> GenPopular["gen_popular_issues.py"]
    end
    
    subgraph "Configuration (mkdocs.yml)"
        SiteInfo["Site metadata"]
        Theme["Material theme"]
        Plugins["MkDocs plugins"]
        Extensions["Markdown extensions"]
        
        Plugins --> Search["search"]
        Plugins --> Autorefs["autorefs"]
        Plugins --> GenFiles["gen-files"]
        Plugins --> SectionIndex["section-index"]
        Plugins --> Mkdocstrings["mkdocstrings[python]"]
        Plugins --> Social["social"]
        Plugins --> Mknotebooks["mknotebooks"]
        Plugins --> MaterialPlausible["material-plausible"]
        Plugins --> Glightbox["glightbox"]
        Plugins --> ComponentsGallery["distilabel/components-gallery"]
    end
    
    subgraph "API Reference Generation"
        SrcCode["src/distilabel/"]
        GenRefPages --> ScanPython["Scan Python files"]
        ScanPython --> CreateMarkdown["Generate .md files"]
        CreateMarkdown --> ApiReference["reference/"]
        Mkdocstrings --> ParseDocstrings["Parse Google-style docstrings"]
    end
    
    subgraph "Build Process"
        MkdocsBuild["mkdocs build"]
        MikeVersioning["mike deploy"]
        
        MkdocsBuild --> SiteDir["site/"]
        MikeVersioning --> GhPages["gh-pages branch"]
    end
    
    DocsDir --> MkdocsBuild
    MkdocsYml --> MkdocsBuild
    ApiReference --> MkdocsBuild
    
    MkdocsBuild --> MikeVersioning
```

### MkDocs Configuration

The [mkdocs.yml:1-270]() file configures the entire documentation system:

**Theme Configuration** [mkdocs.yml:49-92]():
- **Material theme** with custom logo and favicon
- **Dark/light mode** support with auto-detection
- **Navigation features**: instant loading, sections, tabs, footer, top button, tracking, breadcrumb path
- **Content features**: code copying, annotations, tabbed content, edit actions
- **Search features**: suggestions, highlighting, sharing

**Markdown Extensions** [mkdocs.yml:100-129]():
- `pymdownx.superfences` with mermaid diagram support [mkdocs.yml:113-117]()
- `pymdownx.snippets` for including external code [mkdocs.yml:118-120]()
- `pymdownx.arithmatex` for LaTeX math rendering
- `pymdownx.tabbed` for tabbed content blocks
- `admonition` and `pymdownx.details` for callout boxes
- `footnotes` and `toc` for navigation

**Plugin Configuration** [mkdocs.yml:131-169]():
- **mkdocstrings** [mkdocs.yml:138-163](): Generates API documentation from Python docstrings with Google-style formatting
- **gen-files** [mkdocs.yml:134-136](): Executes scripts for automated content generation
- **section-index**: Creates index pages for sections
- **autorefs**: Enables cross-referencing between pages
- **social**: Generates social media cards
- **mknotebooks**: Renders Jupyter notebooks
- **components-gallery**: Custom plugin for component documentation [mkdocs.yml:168-169]()

### Automated API Reference Generation

The [docs/scripts/gen_ref_pages.py:1-52]() script automatically generates API reference documentation:

1. **Scans** the `src/distilabel` directory for Python files [docs/scripts/gen_ref_pages.py:23-28]()
2. **Excludes** utility files [docs/scripts/gen_ref_pages.py:24]()
3. **Generates** markdown files with mkdocstrings directives [docs/scripts/gen_ref_pages.py:44-46]()
4. **Creates** navigation structure [docs/scripts/gen_ref_pages.py:50-51]()

Example generated reference file:
```markdown
::: distilabel.pipeline.local.Pipeline
```

The mkdocstrings plugin then parses the Python source, extracts docstrings, and renders them as formatted documentation.

### Documentation Versioning

Documentation is versioned using **mike** [pyproject.toml:61](), which manages multiple versions on the `gh-pages` branch:

- **Development version** (`dev`): Built from `develop` branch [.github/workflows/docs.yml:53-56]()
- **Release versions**: Built from git tags with `latest` alias [.github/workflows/docs.yml:58-61]()

The version selector is configured in [mkdocs.yml:12-14]():
```yaml
extra:
  version:
    provider: mike
```

### PR Documentation Preview

The [.github/workflows/docs-pr.yml:1-84]() workflow builds preview documentation for pull requests:

1. Builds documentation from PR branch [.github/workflows/docs-pr.yml:48-51]()
2. Deploys to `pr-{number}` version with `hidden=true` property
3. Comments on PR with preview link [.github/workflows/docs-pr.yml:55-83]()
4. Avoids duplicate comments by checking existing comments [.github/workflows/docs-pr.yml:63-73]()

When a PR is closed, [.github/workflows/docs-pr-close.yml:1-42]() removes the preview version to keep the gh-pages branch clean.

### Documentation Dependencies

Installation is handled by [scripts/install_docs_dependencies.sh:1-10](), which installs the `docs` extra from [pyproject.toml:53-67]():

- **mkdocs-material** (≥9.5.17) - Material theme
- **mkdocstrings[python]** (≥0.24.0) - API reference generation
- **mkdocs-literate-nav** (≥0.6.1) - Navigation from markdown
- **mkdocs-section-index** (≥0.3.8) - Section index pages
- **mkdocs-gen-files** (≥0.5.0) - Automated file generation
- **mkdocs-glightbox** (≥0.4.0) - Image lightbox
- **material-plausible-plugin** (≥0.2.0) - Analytics
- **mike** (≥2.0.0) - Version management
- **Pillow** (≥9.5.0) and **CairoSVG** (≥2.7.1) - Social card generation
- **mknotebooks** (≥0.8.0) - Jupyter notebook rendering
- **pandas** (≥2.0) and **tabulate** (≥0.9.0) - Table rendering

### Analytics and Feedback

Documentation includes Plausible analytics [mkdocs.yml:24-40]() with user feedback widgets on each page, allowing users to rate pages as helpful or not, with the latter prompting them to open a GitHub issue.

**Sources**: [mkdocs.yml:1-270](), [docs/scripts/gen_ref_pages.py:1-52](), [.github/workflows/docs.yml:1-62](), [.github/workflows/docs-pr.yml:1-84](), [.github/workflows/docs-pr-close.yml:1-42](), [scripts/install_docs_dependencies.sh:1-10](), [pyproject.toml:53-67]()

## Documentation Deployment Workflow

The documentation deployment follows a strict workflow to maintain consistency and enable preview functionality.

### Deployment Flow

```mermaid
graph TB
    subgraph "Source Branches"
        Develop["develop branch"]
        PRBranch["PR branch"]
        TagRef["git tag"]
    end
    
    subgraph "GitHub Actions"
        DocsWorkflow[".github/workflows/docs.yml"]
        PRWorkflow[".github/workflows/docs-pr.yml"]
        CleanupWorkflow[".github/workflows/docs-pr-close.yml"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout gh-pages"]
        CheckoutSource["Checkout source"]
        SetupPython["Setup Python 3.11"]
        InstallDeps["install_docs_dependencies.sh"]
        StrictBuild["mkdocs build --strict"]
        SetGitCreds["Configure git"]
    end
    
    subgraph "Deployment"
        MikeDeployDev["mike deploy dev --push"]
        MikeDeployTag["mike deploy TAG latest --update-aliases --push"]
        MikeDeployPR["mike deploy pr-N --prop-set hidden=true --push"]
        MikeDelete["mike delete pr-N --push"]
        CommentPR["Comment with preview link"]
    end
    
    subgraph "gh-pages Branch"
        DevDocs["dev/"]
        LatestDocs["latest/"]
        VersionDocs["v1.x.x/"]
        PRDocs["pr-123/ (hidden)"]
        VersionsJson["versions.json"]
    end
    
    Develop --> DocsWorkflow
    PRBranch --> PRWorkflow
    TagRef --> DocsWorkflow
    
    DocsWorkflow --> Checkout
    PRWorkflow --> Checkout
    CleanupWorkflow --> CheckoutSource
    
    Checkout --> CheckoutSource
    CheckoutSource --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> StrictBuild
    StrictBuild --> SetGitCreds
    
    SetGitCreds --> MikeDeployDev
    SetGitCreds --> MikeDeployTag
    SetGitCreds --> MikeDeployPR
    SetGitCreds --> MikeDelete
    
    MikeDeployDev --> DevDocs
    MikeDeployTag --> LatestDocs
    MikeDeployTag --> VersionDocs
    MikeDeployPR --> PRDocs
    MikeDeployPR --> CommentPR
    
    MikeDelete -.removes.-> PRDocs
    
    MikeDeployDev --> VersionsJson
    MikeDeployTag --> VersionsJson
    MikeDeployPR --> VersionsJson
```

### Concurrency Management

All documentation workflows use a shared concurrency group [.github/workflows/docs.yml:11-13]():
```yaml
concurrency:
  group: distilabel-docs
  cancel-in-progress: false
```

This ensures that documentation deployments run sequentially to prevent race conditions when updating the `gh-pages` branch.

### Main Documentation Workflow

The [.github/workflows/docs.yml:1-62]() workflow handles production documentation:

**Triggers**:
- Pushes to `develop` branch → deploys to `dev` version
- Pushes to tags → deploys to tagged version with `latest` alias

**Key Steps**:
1. **Checkout gh-pages first** [.github/workflows/docs.yml:23-26]() - Required for mike to work correctly
2. **Checkout source** [.github/workflows/docs.yml:28]() - Overlay source code on top
3. **Cache dependencies** [.github/workflows/docs.yml:35-39]() with key including pyproject.toml hash
4. **Strict build** [.github/workflows/docs.yml:45-46]() - Fails on warnings to ensure documentation quality
5. **Configure git credentials** [.github/workflows/docs.yml:48-51]() - Uses github.actor for commits
6. **Deploy with mike** [.github/workflows/docs.yml:53-61]() - Different commands for dev vs tagged releases

**Environment Variables**:
- `GITHUB_TOKEN` [.github/workflows/docs.yml:56]() - Authenticates pushes to gh-pages

### PR Preview Workflow

The [.github/workflows/docs-pr.yml:1-84]() workflow creates temporary documentation previews:

**Triggers**: Pull request opened or synchronized

**Unique Features**:
1. **Hidden versions** [.github/workflows/docs-pr.yml:51](): `--prop-set hidden=true` prevents PR previews from appearing in version selector
2. **Smart commenting** [.github/workflows/docs-pr.yml:55-83](): Uses GitHub API to check for existing comments before posting, preventing spam
3. **Preview URL pattern**: `https://distilabel.argilla.io/pr-{number}/`

**Comment Logic** [.github/workflows/docs-pr.yml:63-73]():
```javascript
const botComment = comments.data.find(comment => 
  comment.user.type === 'Bot' && 
  comment.body.includes('Documentation for this PR has been built')
);
```

### PR Cleanup Workflow

The [.github/workflows/docs-pr-close.yml:1-42]() workflow removes PR documentation when PRs close:

**Trigger**: Pull request closed event

**Steps**:
1. Checkout merged branch [.github/workflows/docs-pr-close.yml:19-23]()
2. Install dependencies [.github/workflows/docs-pr-close.yml:30-31]()
3. Delete PR version [.github/workflows/docs-pr-close.yml:38-41]() using `mike delete pr-$PR_NUMBER --push`

This keeps the gh-pages branch clean and prevents accumulation of stale preview documentation.

**Sources**: [.github/workflows/docs.yml:1-62](), [.github/workflows/docs-pr.yml:1-84](), [.github/workflows/docs-pr-close.yml:1-42]()

## Contribution Workflow

The distilabel project welcomes contributions from the community with clear guidelines and support channels.

### Community Resources

The [docs/sections/community/index.md:1-60]() page outlines community engagement channels:

- **Discord**: Direct support in #argilla-general and #argilla-help channels
- **Community Meetups**: Bi-weekly events for presentations and discussions
- **Changelog**: Release notes at https://github.com/argilla-io/distilabel/releases
- **Roadmap**: Project planning at https://github.com/orgs/argilla-io/projects/15

### Contribution Entry Points

The [README.md:156-158]() directs contributors to:
- **Good first issues**: https://github.com/argilla-io/distilabel/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22
- **New issue creation**: https://github.com/argilla-io/distilabel/issues/new/choose

### Project Metadata

Project information is defined in [pyproject.toml:5-22]():
- **Name**: distilabel
- **Description**: AI Feedback (AIF) framework for building datasets with and for LLMs
- **License**: Apache-2.0
- **Python requirement**: ≥3.9
- **Keywords**: llm, annotation, alignment, synthetic, data, rlaif
- **Authors**: Argilla team

### Project URLs

[pyproject.toml:110-113]() defines key project resources:
- **Documentation**: https://distilabel.argilla.io/
- **Issues**: https://github.com/argilla/distilabel/issues
- **Source**: https://github.com/argilla/distilabel

### Badges for Community Projects

Both [README.md:144-154]() and [docs/sections/community/index.md:46-56]() provide distilabel badges for community datasets and models:

**Light mode badge**:
```markdown
[<img src="https://raw.githubusercontent.com/argilla-io/distilabel/main/docs/assets/distilabel-badge-light.png" alt="Built with Distilabel" width="200" height="32"/>](https://github.com/argilla-io/distilabel)
```

**Dark mode badge**:
```markdown
[<img src="https://raw.githubusercontent.com/argilla-io/distilabel/main/docs/assets/distilabel-badge-dark.png" alt="Built with Distilabel" width="200" height="32"/>](https://github.com/argilla-io/distilabel)
```

These badges help identify community-created datasets on the Hugging Face Hub.

### Build System

The project uses Hatchling as the build backend [pyproject.toml:1-3]():
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Version is sourced from [pyproject.toml:115-116]():
```toml
[tool.hatch.version]
path = "src/distilabel/__init__.py"
```

### CLI Entry Point

The distilabel CLI is registered as a script entry point [pyproject.toml:45-46]():
```toml
[project.scripts]
distilabel = "distilabel.cli.app:app"
```

### MkDocs Plugin Entry Point

Custom MkDocs plugins are registered [pyproject.toml:48-49]():
```toml
[project.entry-points."mkdocs.plugins"]
"distilabel/components-gallery" = "distilabel.utils.mkdocs.components_gallery:ComponentsGalleryPlugin"
```

**Sources**: [README.md:156-158](), [docs/sections/community/index.md:1-60](), [pyproject.toml:5-22](), [pyproject.toml:45-49](), [pyproject.toml:110-116]()

## Development Workflow Diagram

The complete development workflow integrates all components:

```mermaid
graph TB
    subgraph "Developer Actions"
        Clone["git clone"]
        CreateBranch["git checkout -b feature"]
        Code["Write code"]
        LocalTest["make lint<br/>make unit-tests"]
        Commit["git commit"]
        Push["git push"]
        OpenPR["Create Pull Request"]
    end
    
    subgraph "Local Development"
        InstallScript["scripts/install_dependencies.sh"]
        PreCommit["pre-commit hooks"]
        RuffFormat["ruff format"]
        RuffLint["ruff check"]
        PyTest["pytest tests/unit<br/>pytest tests/integration"]
    end
    
    subgraph "CI/CD (GitHub Actions)"
        TestMatrix["Test on Python 3.9-3.12"]
        BenchmarkRun["CodSpeed benchmarks"]
        DocsBuild["mkdocs build --strict"]
        DocsPreview["mike deploy pr-N"]
        CommentLink["Comment preview link"]
    end
    
    subgraph "Review Process"
        CodeReview["Code review"]
        DocReview["Documentation review"]
        TestReview["Test results review"]
        Approval["Approve PR"]
    end
    
    subgraph "Merge and Deploy"
        MergePR["Merge to develop"]
        CleanupDocs["Delete pr-N docs"]
        DevDocs["Deploy dev docs"]
        CreateTag["Create release tag"]
        ReleaseWorkflow["Deploy versioned docs"]
        PyPIPublish["Publish to PyPI"]
    end
    
    Clone --> InstallScript
    InstallScript --> CreateBranch
    CreateBranch --> Code
    Code --> LocalTest
    
    LocalTest --> RuffFormat
    LocalTest --> RuffLint
    LocalTest --> PyTest
    
    PyTest --> Commit
    Commit --> PreCommit
    PreCommit --> Push
    Push --> OpenPR
    
    OpenPR --> TestMatrix
    OpenPR --> BenchmarkRun
    OpenPR --> DocsBuild
    DocsBuild --> DocsPreview
    DocsPreview --> CommentLink
    
    TestMatrix --> TestReview
    DocsBuild --> DocReview
    CommentLink --> CodeReview
    
    TestReview --> Approval
    DocReview --> Approval
    CodeReview --> Approval
    
    Approval --> MergePR
    MergePR --> CleanupDocs
    MergePR --> DevDocs
    
    DevDocs --> CreateTag
    CreateTag --> ReleaseWorkflow
    ReleaseWorkflow --> PyPIPublish
```

**Development Steps**:

1. **Setup**: Clone repository and run [scripts/install_dependencies.sh]() to install all dependencies
2. **Branch**: Create feature branch from `develop`
3. **Development**: Write code with local testing via `make lint` and `make unit-tests`
4. **Pre-commit**: Hooks run automatically on commit [pyproject.toml:52]()
5. **Pull Request**: Opens automatically triggers CI/CD:
   - Tests across Python versions [.github/workflows/test.yml]()
   - Performance benchmarks [.github/workflows/codspeed.yml]()
   - Documentation preview [.github/workflows/docs-pr.yml]()
6. **Review**: Team reviews code, tests, and documentation
7. **Merge**: Approved PRs merge to `develop`
8. **Deployment**: 
   - Development docs update automatically [.github/workflows/docs.yml:53-56]()
   - Tags trigger versioned release [.github/workflows/docs.yml:58-61]()
9. **Cleanup**: PR documentation removed [.github/workflows/docs-pr-close.yml]()

**Sources**: [scripts/install_dependencies.sh:1-18](), [Makefile:1-22](), [.github/workflows/test.yml:1-67](), [.github/workflows/docs-pr.yml:1-84](), [.github/workflows/docs.yml:1-62](), [.github/workflows/docs-pr-close.yml:1-42]()