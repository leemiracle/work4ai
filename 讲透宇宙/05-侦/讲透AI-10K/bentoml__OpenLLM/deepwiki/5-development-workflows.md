<!-- source: DeepWiki mcp.deepwiki.com · repo bentoml/OpenLLM · page 5 Development Workflows · fetched 2026-11-19 -->

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/create-releases.yml](.github/workflows/create-releases.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [release.sh](release.sh)

</details>



This page documents the development processes, practices, and workflows used in the OpenLLM project. It covers environment setup, development practices, release procedures, and continuous integration pipelines. For specific guidance on contributing new models or features, see [Contributing](#6).

## Development Environment Setup

The first step in contributing to OpenLLM is setting up a proper development environment.

```mermaid
flowchart TD
    Start["Start Development"] --> Fork["Fork OpenLLM Repository"]
    Fork --> Clone["Clone Repository Locally"]
    Clone --> SetupRemote["Configure Upstream Remote"]
    SetupRemote --> SetupPython["Set Up Python Environment"]
    SetupPython --> Ready["Ready for Development"]

    subgraph "Local Repository Configuration"
        SetupRemote --> AddRemote["git remote add upstream\ngit@github.com:bentoml/OpenLLM.git"]
        AddRemote --> FetchUpstream["git fetch upstream --tags"]
        FetchUpstream --> SetUpstream["git branch --set-upstream-to=upstream/main"]
    end

    subgraph "Python Environment"
        SetupPython --> PythonVersion["Link .python-version-default to .python-version"]
        PythonVersion --> InstallDeps["Install Development Dependencies"]
    end
```

Sources: [DEVELOPMENT.md:20-52]()

### Prerequisites

- Git
- Python 3.8+
- GitHub account for forking the repository

### Setup Steps

1. Fork the OpenLLM repository from GitHub
2. Clone your forked repository locally
   ```bash
   git clone git@github.com:username/OpenLLM.git && cd openllm
   ```
3. Add the upstream remote repository
   ```bash
   git remote add upstream git@github.com:bentoml/OpenLLM.git
   ```
4. Configure Git to pull from the upstream remote
   ```bash
   git switch main
   git fetch upstream --tags
   git branch --set-upstream-to=upstream/main
   ```
5. Link the Python version file (optional)
   ```bash
   ln .python-version-default .python-version
   ```

Sources: [DEVELOPMENT.md:20-52]()

## Development Process

The development process in OpenLLM generally follows a GitHub-based workflow for contributions.

```mermaid
flowchart LR
    Start["Start Development"] --> CreateBranch["Create Feature Branch"]
    CreateBranch --> ImplementChanges["Implement Changes"]
    ImplementChanges --> TestChanges["Test Changes"]
    TestChanges --> CreatePR["Create Pull Request"]
    CreatePR --> CodeReview["Code Review"]
    CodeReview --> MergePR["Merge PR"]
    
    subgraph "Types of Contributions"
        AddModels["Add New Models"]
        AddBentos["Add New Bentos"]
        AddRepos["Add Custom Repositories"]
    end
    
    ImplementChanges --> AddModels
    ImplementChanges --> AddBentos
    ImplementChanges --> AddRepos
```

### Contribution Types

OpenLLM supports several types of contributions:

1. **Adding new models** - Add a new LLM by updating the `recipe.yaml` file
2. **Adding bentos** - Update the generated bentos in the repository
3. **Adding repos** - Create and add custom managed git repositories

Sources: [DEVELOPMENT.md:53-113]()

### Adding New Models

To add a new model to OpenLLM, follow this structure in `recipe.yaml`:

```yaml
"<model_name>:<model_tag>":
  project: vllm-chat
  service_config:
    name: model_name
    traffic:
      timeout: 300
    resources:
      gpu: 1
      gpu_type: nvidia-tesla-l4
  engine_config:
    model: path/to/model
    max_model_len: 4096
    dtype: half
  chat_template: template_name
```

Then generate the required bentos:

```bash
BENTOML_HOME=$(openllm repo default)/bentoml/bentos python make.py <model_name>:<model_tag>
```

Sources: [DEVELOPMENT.md:57-102]()

## Release Process

OpenLLM uses a structured release process managed through the `release.sh` script, which automates version increments and git tag creation.

```mermaid
flowchart TD
    Start["Start Release Process"] --> RunScript["Run release.sh script"]
    RunScript --> SelectReleaseType["Select Release Type:\nmajor|minor|patch|alpha"]
    
    SelectReleaseType --> MajorRelease["Major Release\nIncrement first digit\nReset others to 0"]
    SelectReleaseType --> MinorRelease["Minor Release\nIncrement second digit\nReset patch to 0"]
    SelectReleaseType --> PatchRelease["Patch Release\nIncrement third digit"]
    SelectReleaseType --> AlphaRelease["Alpha Release\nAppend/increment alpha suffix"]
    
    MajorRelease --> CreateTag["Create Git Tag\nv{VERSION}"]
    MinorRelease --> CreateTag
    PatchRelease --> CreateTag
    AlphaRelease --> CreateTag
    
    CreateTag --> PushTag["Push Tag to GitHub"]
    PushTag --> TriggerWorkflow["Trigger GitHub\nWorkflow"]

    subgraph "Version Format"
        VersionNumber["MAJOR.MINOR.PATCH[-alpha[.NUM]]"]
    end
```

### Version Numbering Scheme

OpenLLM follows semantic versioning with the format `MAJOR.MINOR.PATCH[-alpha[.NUM]]`:

- **Major version**: Incremented for incompatible API changes
- **Minor version**: Incremented for backward-compatible functionality additions
- **Patch version**: Incremented for backward-compatible bug fixes
- **Alpha suffix**: Used for pre-release versions

### Using release.sh

The release script handles version increments and tag creation:

```bash
./release.sh --release <major|minor|patch|alpha>
```

This will:
1. Determine the current version from the latest git tag
2. Increment the appropriate version component
3. Create and push a new git tag

Sources: [release.sh:1-114]()

## CI/CD Pipeline

OpenLLM uses GitHub Actions for continuous integration and deployment.

```mermaid
flowchart TD
    PushTag["Push Git Tag"] --> TriggerBuild["Trigger Build Workflow"]
    TriggerBuild --> SetupPython["Set Up Python Environment"]
    SetupPython --> BuildPackage["Build Python Package"]
    BuildPackage --> UploadArtifacts["Upload Build Artifacts"]
    UploadArtifacts --> TriggerRelease["Trigger Release Workflow"]
    
    TriggerRelease --> DownloadArtifacts["Download Artifacts"]
    DownloadArtifacts --> PublishPyPI["Publish to PyPI"]
    PublishPyPI --> CreateGHRelease["Create GitHub Release"]
    
    subgraph "Build Job"
        SetupPython
        BuildPackage
        UploadArtifacts
    end
    
    subgraph "Release Job"
        DownloadArtifacts
        PublishPyPI
        CreateGHRelease
    end
```

### GitHub Actions Workflows

The main workflow for releases is defined in `.github/workflows/create-releases.yml` and consists of two main jobs:

1. **Build job**:
   - Triggered when a tag is pushed
   - Sets up Python environment
   - Builds the Python package
   - Uploads build artifacts

2. **Release job**:
   - Downloads artifacts from the build job
   - Publishes the package to PyPI
   - Creates a GitHub release with auto-generated release notes

| Job | Key Steps | Outputs |
|-----|-----------|---------|
| Build | Setup Python, Build package | Distribution files (.whl, .tar.gz) |
| Release | Download artifacts, Publish to PyPI | Published package, GitHub Release |

Sources: [.github/workflows/create-releases.yml:1-53]()

### Release Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant GHA as "GitHub Actions"
    participant PyPI as "PyPI"
    
    Dev->>Dev: Update code and prepare for release
    Dev->>Dev: Run "./release.sh --release <type>"
    Dev->>Git: Push new version tag
    Git->>GHA: Trigger workflow on tag push
    
    GHA->>GHA: Set up Python environment
    GHA->>GHA: Build Python package
    GHA->>GHA: Upload build artifacts
    
    GHA->>GHA: Download artifacts
    GHA->>PyPI: Publish package
    GHA->>Git: Create GitHub release
    
    Note over Git,PyPI: Release complete and available for users
```

Sources: [.github/workflows/create-releases.yml:1-53](), [release.sh:1-114]()

## Code Organization and Git Configuration

OpenLLM repository uses specific Git configurations to maintain code organization and consistency.

### Git Attributes

The `.gitattributes` file configures line endings and export substitution for Git archival:

```
* text=auto eol=lf
# Needed for setuptools-scm-git-archive
.git_archival.txt  export-subst
```

This ensures:
- Consistent line endings (LF) across all platforms
- Proper handling of text files
- Support for setuptools-scm-git-archive for version management

Sources: [.gitattributes:1-4]()

## Recommended Development Practices

When working on OpenLLM, consider these best practices:

1. **Create focused pull requests** - Keep changes small and focused on a single issue
2. **Add tests** - Ensure your changes are covered by tests
3. **Follow existing code style** - Maintain consistency with the existing codebase
4. **Update documentation** - Keep documentation in sync with code changes
5. **Engage with the community** - Join the [Discord Channel](https://l.bentoml.com/join-openllm-discord) for questions

Sources: [DEVELOPMENT.md:1-9]()

---

