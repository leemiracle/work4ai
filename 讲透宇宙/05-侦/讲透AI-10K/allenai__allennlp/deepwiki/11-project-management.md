<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/allennlp · page 11 Project Management · fetched 2026-11-19 -->

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cffconvert.yml](.github/workflows/cffconvert.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/issues.yml](.github/workflows/issues.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.test](Dockerfile.test)
- [Makefile](Makefile)
- [RELEASE_PROCESS.md](RELEASE_PROCESS.md)
- [allennlp/common/file_utils.py](allennlp/common/file_utils.py)
- [constraints.txt](constraints.txt)
- [dev-requirements.txt](dev-requirements.txt)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)
- [scripts/check_torch_version.py](scripts/check_torch_version.py)
- [scripts/close_stale_issues.py](scripts/close_stale_issues.py)
- [scripts/get_version.py](scripts/get_version.py)
- [scripts/ping_issue_assignees.py](scripts/ping_issue_assignees.py)
- [scripts/release_notes.py](scripts/release_notes.py)
- [setup.py](setup.py)
- [tests/common/file_utils_test.py](tests/common/file_utils_test.py)

</details>



This page outlines how the AllenNLP project is managed, including contribution guidelines, release processes, CI/CD pipelines, and issue management. It serves as a reference for both contributors and maintainers of the AllenNLP library.

## Contribution Process

AllenNLP follows a standard GitHub-based development workflow. This section describes how to contribute to the project.

### Contribution Workflow

Diagram: Contribution Workflow
```mermaid
graph TD
    Fork["Fork Repository"] --> Clone["Clone Fork"]
    Clone --> AddUpstream["Add Upstream Remote"]
    AddUpstream --> CreateBranch["Create Feature Branch"]
    CreateBranch --> MakeChanges["Make Changes"]
    MakeChanges --> RunChecks["Run Code Checks"]
    RunChecks --> UpdateChangelog["Update CHANGELOG.md"]
    UpdateChangelog --> PushChanges["Push Changes"]
    PushChanges --> CreatePR["Create Pull Request"]
    CreatePR --> CIRuns["CI Pipeline Runs"]
    CIRuns --> AddressFeedback["Address Review Feedback"]
    AddressFeedback --> PRMerged["PR Merged"]
```

Sources: [CONTRIBUTING.md](), [.github/workflows/ci.yml]()

### Setting up a Development Environment

To contribute to AllenNLP, you need to set up a development environment:

1. Fork the AllenNLP repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/USERNAME/allennlp.git
   ```
3. Add the upstream remote:
   ```bash
   git remote add upstream https://github.com/allenai/allennlp.git
   ```
4. Create a Python virtual environment (Python 3.7+)
5. Install the package in development mode:
   ```bash
   pip install -U pip setuptools wheel
   pip install -e .[dev,all]
   ```

Sources: [CONTRIBUTING.md:43-85](), [setup.py:71-106]()

### Code Quality Checks

Before submitting a pull request, run these checks:

| Check | Command | Purpose |
|-------|---------|---------|
| Formatting | `black .` | Format code consistently |
| Linting | `flake8 .` | Check code style |
| Type Checking | `make typecheck` | Verify type annotations |
| Unit Tests | `pytest -v --cov=allennlp` | Run tests and check coverage |
| Documentation | `make build-docs` | Build API documentation |

The CI pipeline runs these checks automatically on pull requests.

Sources: [CONTRIBUTING.md:114-158](), [Makefile:52-86](), [.github/workflows/ci.yml:62-85]()

## Release Process

AllenNLP follows semantic versioning for releases. The release process is documented in the `RELEASE_PROCESS.md` file.

### Release Workflow

Diagram: Release Workflow
```mermaid
graph TD
    SetVersion["update_version(allennlp/version.py)"] --> UpdateChangelog["update_changelog(CHANGELOG.md)"]
    UpdateChangelog --> UpdateCitation["update_citation(CITATION.cff)"]
    UpdateCitation --> CommitChanges["git_commit(prepare_release)"]
    CommitChanges --> TagRelease["git_tag(TAG)"]
    TagRelease --> PushTag["git_push_tags()"]
    PushTag --> EditRelease["edit_github_release()"]
    EditRelease --> WorkflowRuns["github_actions_workflow.run()"]
    WorkflowRuns --> BuildPackage["build_package(setup.py)"]
    BuildPackage --> TestPackage["test_package_installation()"]
    BuildPackage --> BuildDocs["build_docs(mkdocs.yml)"]
    BuildPackage --> BuildDocker["build_docker_image(Dockerfile)"]
    TestPackage --> PublishPyPI["publish_to_pypi()"]
    BuildDocs --> PublishDocs["publish_docs(allennlp-docs)"]
    BuildDocker --> PublishDocker["publish_docker(allennlp/allennlp:TAG)"]
```

Sources: [RELEASE_PROCESS.md](), [.github/workflows/ci.yml:256-642]()

### Version Management

AllenNLP uses semantic versioning:

1. The version is stored in `allennlp/version.py`
2. The format is MAJOR.MINOR.PATCH:
   - MAJOR: Incompatible API changes
   - MINOR: Add functionality in a backward-compatible manner
   - PATCH: Backward-compatible bug fixes
3. The `scripts/get_version.py` script retrieves version information:
   ```bash
   python scripts/get_version.py current  # Current version
   python scripts/get_version.py latest   # Latest released version
   python scripts/get_version.py stable   # Latest stable version
   ```

Sources: [RELEASE_PROCESS.md:24-30](), [scripts/get_version.py]()

### Creating a Release

To create a new release:

1. Set the environment variable `TAG` (e.g., `export TAG='v1.0.0'`)
2. Update `allennlp/version.py` with the correct version
3. Update `CHANGELOG.md` to move changes from "Unreleased" to the new version
4. Update `CITATION.cff` to reference the new version
5. Commit and push these changes:
   ```bash
   git commit -a -m "Prepare for release $TAG" && git push
   ```
6. Tag the release:
   ```bash
   git tag $TAG -m "Release $TAG" && git push --tags
   ```
7. Edit the release on GitHub, adding release notes generated with:
   ```bash
   python scripts/release_notes.py
   ```
8. Publish the release on GitHub, which triggers the CI/CD pipeline

Sources: [RELEASE_PROCESS.md:8-58](), [scripts/release_notes.py]()

### Release Artifacts

Each release produces the following artifacts:

| Artifact | Location | Purpose |
|----------|----------|---------|
| Python Package | PyPI | Installation via pip |
| Docker Image | Docker Hub | Containerized usage |
| Documentation | Website | API reference |

Sources: [.github/workflows/ci.yml:399-453](), [.github/workflows/ci.yml:614-642](), [.github/workflows/ci.yml:456-612]()

## CI/CD Pipeline

AllenNLP uses GitHub Actions for continuous integration and deployment. The workflow is defined in `.github/workflows/ci.yml`.

### CI/CD Workflow

Diagram: CI/CD Pipeline
```mermaid
graph TD
    PR["pull_request_event"] --> Changelog["job:changelog"]
    PR --> Style["job:style"]
    PR --> Checks["job:checks(lint,typecheck,test)"]
    PR --> TestPackage["job:test_package"]
    PR --> BuildDocs["job:docs"]
    
    Release["release_event"] --> BuildChecks["job:checks(all_tests)"]
    BuildChecks --> BuildPkg["job:build_package"]
    BuildPkg --> TestPkg["job:test_package"]
    BuildPkg --> DockerImage["job:docker"]
    BuildPkg --> BuildDocs["job:docs"]
    
    TestPkg --> PublishPyPI["job:publish"]
    DockerImage --> PublishDocker["docker_push(allennlp/allennlp:TAG)"]
    BuildDocs --> PublishDocs["job:docs(deploy)"]
```

Sources: [.github/workflows/ci.yml]()

### CI Jobs

The CI pipeline includes the following jobs:

| Job | Purpose | Trigger |
|-----|---------|---------|
| changelog | Check CHANGELOG updates | Pull Request |
| style | Check code formatting | Pull Request, Push |
| checks | Run flake8, mypy, tests | Pull Request, Push |
| build_package | Build Python package | Pull Request, Push, Release |
| test_package | Test package installation | After build_package |
| docker | Build Docker image | Release |
| docs | Build documentation | Pull Request, Push, Release |
| publish | Publish to PyPI | Release |

Sources: [.github/workflows/ci.yml:43-222](), [.github/workflows/ci.yml:256-642]()

## Issue Management

AllenNLP uses GitHub Issues for tracking bugs, feature requests, and other tasks. Two automated scripts help manage issues.

### Issue Workflow

Diagram: Issue Management Workflow
```mermaid
graph TD
    CreateIssue["create_issue()"] --> TriageIssue["triage_issue()"]
    TriageIssue --> AssignIssue["assign_issue()"]
    AssignIssue --> WorkOnIssue["work_on_issue()"]
    WorkOnIssue --> CreatePR["create_pull_request()"]
    CreatePR --> CloseIssue["close_issue()"]
    
    Inactive["issue_inactive(days>14)"] --> NoAssignee["has_no_assignee?"]
    NoAssignee -- "Yes" --> CloseStale["close_stale_issues.py"]
    NoAssignee -- "No" --> PingAssignee["ping_issue_assignees.py"]
```

Sources: [.github/workflows/issues.yml](), [scripts/close_stale_issues.py](), [scripts/ping_issue_assignees.py]()

### Automated Issue Management

The project uses two scripts to automate issue management:

1. **Closing Stale Issues**: The `scripts/close_stale_issues.py` script automatically closes issues that:
   - Have no milestone
   - Have no assignees
   - Are not pull requests
   - Have had no activity for 7+ days
   - Were created 14+ days ago
   - Don't have exemption labels

2. **Pinging Assignees**: The `scripts/ping_issue_assignees.py` script pings assignees of issues that:
   - Have no milestone
   - Have assignees
   - Are not pull requests
   - Have had no activity for 14+ days

These scripts run on a schedule defined in `.github/workflows/issues.yml`.

Sources: [scripts/close_stale_issues.py:10-34](), [scripts/ping_issue_assignees.py:12-24](), [.github/workflows/issues.yml:8-17]()

### Issue Labels

The following labels exempt issues from being marked as stale:

- **contributions welcome**: Suitable for external contributors
- **merge when ready**: Ready for review and merging
- **under development**: Actively being worked on
- **help wanted**: Seeking assistance

Sources: [scripts/close_stale_issues.py:7]()

## Docker Infrastructure

AllenNLP provides Docker images for both development and production use.

### Docker Image Architecture

Diagram: Docker Image Architecture
```mermaid
graph TD
    PyTorchBase["ghcr.io/allenai/pytorch:TORCH_VERSION"] --> CoreImage["allennlp/allennlp(Dockerfile)"]
    CoreImage --> LatestTag["allennlp/allennlp:latest"]
    CoreImage --> VersionTag["allennlp/allennlp:vX.Y.Z-cudaNN.N"]
    
    PyTorchBase --> TestImage["allennlp/test(Dockerfile.test)"]
    TestImage --> TestTag["allennlp/test:latest"]
    
    MainBranch["main_branch_commit"] --> CommitImage["allennlp/commit:SHA"]
```

Sources: [Dockerfile](), [Dockerfile.test](), [.github/workflows/ci.yml:399-453]()

### Production Image

The production Docker image:

1. Is built from the PyTorch base image
2. Installs AllenNLP and its dependencies
3. Sets the entry point to the AllenNLP CLI

The image is built using the `docker-image` target in the Makefile:

```bash
make docker-image DOCKER_IMAGE_NAME="allennlp/allennlp:TAG" DOCKER_TORCH_VERSION="TORCH_VERSION"
```

Sources: [Dockerfile:1-37](), [Makefile:174-181]()

### Test Image

The test Docker image:

1. Is built from the PyTorch base image
2. Installs AllenNLP and development dependencies
3. Sets the entry point to the Makefile

The test image can be built using:

```bash
make docker-test-image
```

Sources: [Dockerfile.test:1-29](), [Makefile:188-195]()

### Using Docker Images

Docker images are published to Docker Hub at:
- `allennlp/allennlp:latest`: Latest release
- `allennlp/allennlp:vX.Y.Z-cudaNN.N`: Specific release with specific CUDA version
- `allennlp/commit:SHA`: Latest commit on main branch

You can run AllenNLP using Docker with:

```bash
docker run --rm allennlp/allennlp:latest [command]
```

Sources: [.github/workflows/ci.yml:399-453](), [Makefile:184-186]()

## Cache Management

AllenNLP provides utilities for managing the cache directory used for downloaded models and datasets.

### TensorCache

The `TensorCache` class provides a key-value store for tensors, keeping the data on disk. This is useful for caching tensor data between runs.

Key features:
- Thread-safe and process-safe
- Supports read-only mode
- Automatically handles tensor devices

```python
from allennlp.common.file_utils import TensorCache

# Create or open a cache
cache = TensorCache("/path/to/cache")

# Store a tensor
cache["key"] = tensor

# Load a tensor
tensor = cache["key"]
```

Sources: [allennlp/common/file_utils.py:157-355]()

### Cache Inspection and Cleanup

AllenNLP provides utilities to inspect and clean up the cache:

```python
from allennlp.common.file_utils import inspect_cache, remove_cache_entries

# View cache contents
inspect_cache()

# Remove entries matching patterns
remove_cache_entries(["pattern*"])
```

These functions help manage the cache directory used by AllenNLP for downloaded resources.

Sources: [allennlp/common/file_utils.py:548-568](), [allennlp/common/file_utils.py:571-614]()

---

