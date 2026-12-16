<!-- source: DeepWiki mcp.deepwiki.com · repo SWivid/F5-TTS · page 6 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/help_wanted.yml](.github/ISSUE_TEMPLATE/help_wanted.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.github/workflows/publish-docker-image.yaml](.github/workflows/publish-docker-image.yaml)
- [.github/workflows/sync-hf.yaml](.github/workflows/sync-hf.yaml)

</details>



This guide provides comprehensive information for contributors to the F5-TTS project. It covers the development workflow, CI/CD processes, code quality standards, and contribution guidelines. For installation instructions, see [Installation](#1.1), and for project structure information, see [Project Structure](#1.2).

## Development Environment Setup

### Prerequisites

- Python 3.10
- Git
- A compatible device for PyTorch (NVIDIA GPU, AMD GPU, Intel GPU, or Apple Silicon)
- Basic understanding of TTS systems and the F5-TTS architecture

### Local Development Setup

1. Fork the F5-TTS repository on GitHub
2. Clone your fork locally
3. Create a virtual environment (recommended Python 3.10)
4. Install PyTorch with the appropriate configuration for your hardware
5. Install the project in development mode

```bash
# Create a python 3.10 environment
conda create -n f5-tts python=3.10
conda activate f5-tts

# Install PyTorch (example for CUDA)
pip install torch==2.4.0+cu124 torchaudio==2.4.0+cu124 --extra-index-url https://download.pytorch.org/whl/cu124

# Clone and install in development mode
git clone https://github.com/YourUsername/F5-TTS.git
cd F5-TTS
pip install -e .
```

### Pre-commit Setup

F5-TTS uses `pre-commit` hooks to enforce code quality standards. Install and configure pre-commit:

```bash
pip install pre-commit
pre-commit install
```

The pre-commit configuration runs automatically on each commit and includes linting, formatting, and other quality checks.

Sources: [README.md:28-32](), [README.md:89-96](), [README.md:34-79](), [README.md:219-231]()

## CI/CD Pipeline and Automation

### GitHub Actions Workflows

F5-TTS uses GitHub Actions for continuous integration and deployment. The repository includes several automated workflows:

CI/CD Pipeline Overview
```mermaid
flowchart TD
    subgraph "Code Changes"
        pr["Pull Request"] --> precommit_check["pre-commit.yaml"]
        push_main["Push to main"] --> precommit_check
        push_main --> docker_build["publish-docker-image.yaml"]
        release["Release Published"] --> hf_sync["sync-hf.yaml"]
    end
    
    subgraph "Automated Actions"
        precommit_check --> precommit_action["pre-commit/action@v3.0.1"]
        docker_build --> docker_login["docker/login-action"]
        docker_build --> docker_metadata["docker/metadata-action"]
        docker_build --> docker_push["docker/build-push-action"]
        hf_sync --> curl_request["cURL POST to HF Space"]
    end
    
    subgraph "Outputs"
        precommit_action --> code_quality["Code Quality Validation"]
        docker_push --> ghcr_image["ghcr.io/swivid/f5-tts"]
        curl_request --> hf_space["Hugging Face Space Sync"]
    end
    
    style precommit_check fill:#f0f0f0
    style docker_build fill:#f0f0f0
    style hf_sync fill:#f0f0f0
```

### Workflow Details

| Workflow | Trigger | Purpose | Key Actions |
|----------|---------|---------|-------------|
| `pre-commit.yaml` | PR, push to main | Code quality checks | `pre-commit/action@v3.0.1` |
| `publish-docker-image.yaml` | Push to main | Docker image publication | `docker/build-push-action` |
| `sync-hf.yaml` | Release published | Sync to Hugging Face Space | cURL POST request |

### Docker Image Publication

The `publish-docker-image.yaml` workflow automatically builds and publishes Docker images to the GitHub Container Registry (`ghcr.io`). The workflow:

1. Runs on Ubuntu with disk space optimization using `jlumbroso/free-disk-space@main`
2. Logs into GitHub Container Registry using `GITHUB_TOKEN`
3. Extracts metadata and tags using `docker/metadata-action`
4. Builds and pushes the image to `ghcr.io/${{ github.repository }}`

### Hugging Face Space Sync

The `sync-hf.yaml` workflow triggers when releases are published, automatically syncing the latest changes to the Hugging Face Space demo by sending a POST request to the refresh endpoint.

Sources: [.github/workflows/pre-commit.yaml:1-14](), [.github/workflows/publish-docker-image.yaml:1-61](), [.github/workflows/sync-hf.yaml:1-17]()

## Code Quality and Standards

### Pre-commit Hooks Configuration

F5-TTS uses automated code quality checks through pre-commit hooks. The `pre-commit.yaml` workflow runs on every pull request and push to main, ensuring consistent code quality across the codebase.

Development Workflow with Quality Gates
```mermaid
flowchart TD
    subgraph "Local Development"
        dev_branch["Feature Branch"]
        local_changes["Code Changes"]
        precommit_local["pre-commit run --all-files"]
        local_tests["Local Testing"]
    end
    
    subgraph "Remote Validation"
        push_pr["Push / Create PR"]
        precommit_ci["pre-commit.yaml workflow"]
        actions_setup["actions/setup-python@v3"]
        precommit_action["pre-commit/action@v3.0.1"]
    end
    
    subgraph "Quality Gates"
        lint_check["Linting Checks"]
        format_check["Format Validation"]
        type_check["Type Checking"]
        test_pass["All Checks Pass"]
    end
    
    dev_branch --> local_changes
    local_changes --> precommit_local
    precommit_local --> local_tests
    local_tests --> push_pr
    
    push_pr --> precommit_ci
    precommit_ci --> actions_setup
    actions_setup --> precommit_action
    
    precommit_action --> lint_check
    precommit_action --> format_check
    precommit_action --> type_check
    
    lint_check --> test_pass
    format_check --> test_pass
    type_check --> test_pass
    
    style precommit_local fill:#f0f0f0
    style precommit_action fill:#f0f0f0
    style test_pass fill:#f0f0f0
```

### Code Structure and Contribution Areas

| Component | Path | Primary Classes/Functions | Contribution Focus |
|-----------|------|---------------------------|-------------------|
| **Model Core** | `src/f5_tts/model/` | `CFM`, `DiT`, `MMDiT`, `UNetT` | Architecture improvements, performance optimization |
| **Inference** | `src/f5_tts/infer/` | `F5TTS`, `infer_cli.py`, `infer_gradio.py` | User experience, API enhancements |
| **Training** | `src/f5_tts/train/` | `Trainer`, `train.py`, `finetune_cli.py` | Training efficiency, convergence improvements |
| **Evaluation** | `src/f5_tts/eval/` | Evaluation metrics, benchmarking | Quality assessment, new metrics |
| **Vocoders** | `src/f5_tts/vocoder/` | `Vocos`, `BigVGAN` | Audio quality, vocoder integration |
| **Runtime** | `src/f5_tts/runtime/` | TensorRT-LLM, optimization | Performance, deployment efficiency |

### Coding Standards

- **Python Style**: PEP 8 compliance enforced by pre-commit hooks
- **Import Organization**: Consistent import ordering and grouping
- **Type Hints**: Encouraged for new code, especially in public APIs
- **Documentation**: Docstrings for all public functions and classes
- **Error Handling**: Proper exception handling with meaningful error messages

Sources: [.github/workflows/pre-commit.yaml:1-14](), [README.md:12-16](), [README.md:24-232]()

## Issue Management System

F5-TTS uses structured issue templates to manage different types of contributions and requests. The issue management system includes four specialized templates:

Issue Template System
```mermaid
flowchart TD
    subgraph "Issue Types"
        bug["Bug Report"]
        help["Help Wanted"]
        feature["Feature Request"]
        question["Question"]
    end
    
    subgraph "Templates"
        bug_template["bug_report.yml"]
        help_template["help_wanted.yml"]
        feature_template["feature_request.yml"]
        question_template["question.yml"]
    end
    
    subgraph "Required Information"
        env_details["Environment Details"]
        repro_steps["Reproduction Steps"]
        expected_behavior["Expected Behavior"]
        actual_behavior["Actual Behavior"]
    end
    
    subgraph "Validation Checks"
        template_check["Template Validation"]
        doc_review["Documentation Review"]
        search_existing["Search Existing Issues"]
        english_lang["English Language"]
    end
    
    bug --> bug_template
    help --> help_template
    feature --> feature_template
    question --> question_template
    
    bug_template --> env_details
    bug_template --> repro_steps
    help_template --> env_details
    help_template --> repro_steps
    
    bug_template --> template_check
    help_template --> template_check
    feature_template --> template_check
    question_template --> template_check
    
    template_check --> doc_review
    doc_review --> search_existing
    search_existing --> english_lang
    
    style bug_template fill:#f0f0f0
    style help_template fill:#f0f0f0
    style feature_template fill:#f0f0f0
    style question_template fill:#f0f0f0
```

### Issue Template Details

| Template | File | Purpose | Required Fields |
|----------|------|---------|-----------------|
| **Bug Report** | `bug_report.yml` | Report bugs and errors | Environment details, reproduction steps, expected/actual behavior |
| **Help Wanted** | `help_wanted.yml` | Usage problems and assistance | Environment details, reproduction steps, expected/actual behavior |
| **Feature Request** | `feature_request.yml` | Suggest new features | Problem description, proposed solution, additional context |
| **Question** | `question.yml` | Research questions and inquiries | Question details with proper markdown |

### Issue Validation Checklist

All issue templates include validation checks that submitters must confirm:

1. **Template Appropriateness**: Correct template for the issue type
2. **Documentation Review**: Thorough review of project documentation
3. **Existing Issue Search**: Search for existing issues, including closed ones
4. **English Language**: Use of English for community communication

### Environment Details Format

For bug reports and help requests, provide detailed environment information:

```
OS: macOS 13.5 / Ubuntu 20.04 / Windows 11
Python: 3.10.12
PyTorch: 2.3.0+cu118
CUDA: 11.8
GPU: RTX 3090 / A100 / Apple M2
Additional dependencies: Gradio 4.44.1, accelerate 0.24.0
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-49](), [.github/ISSUE_TEMPLATE/help_wanted.yml:1-53](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-62](), [.github/ISSUE_TEMPLATE/question.yml:1-27]()

## Pull Request Process

The pull request process integrates with the automated CI/CD pipeline to ensure code quality and consistency.

Pull Request Workflow
```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant fork as "Forked Repository"
    participant main as "Main Repository"
    participant precommit as "pre-commit.yaml"
    participant docker as "publish-docker-image.yaml"
    participant maintainer as "Maintainer"
    
    dev->>fork: Create feature branch
    dev->>fork: Implement changes
    dev->>fork: Run pre-commit locally
    dev->>main: Create Pull Request
    
    main->>precommit: Trigger pre-commit workflow
    precommit->>precommit: Run pre-commit/action@v3.0.1
    
    alt Pre-commit fails
        precommit->>dev: Report failures
        dev->>fork: Fix issues
        dev->>main: Update PR
        main->>precommit: Re-trigger workflow
    end
    
    precommit->>maintainer: Quality checks passed
    maintainer->>main: Review code
    
    alt Changes requested
        maintainer->>dev: Request changes
        dev->>fork: Address feedback
        dev->>main: Update PR
    end
    
    maintainer->>main: Approve and merge
    main->>docker: Trigger Docker image build
    docker->>docker: Build and push to ghcr.io
    
    style precommit fill:#f0f0f0
    style docker fill:#f0f0f0
```

### Pre-commit Integration

Before creating a pull request, ensure your changes pass all quality checks:

```bash
# Run all pre-commit hooks
pre-commit run --all-files

# Run specific hooks
pre-commit run --hook-stage manual

# Update hook versions
pre-commit autoupdate
```

### Pull Request Checklist

- [ ] Code follows project coding standards
- [ ] Pre-commit hooks pass locally
- [ ] Changes are tested (if applicable)
- [ ] Documentation updated (if applicable)
- [ ] Clear, descriptive commit messages
- [ ] PR description explains changes and motivation
- [ ] Related issues referenced (if applicable)

### Code Review Process

1. **Automated Checks**: GitHub Actions run pre-commit hooks automatically
2. **Manual Review**: Maintainers review code for logic, architecture, and best practices
3. **Feedback Incorporation**: Address reviewer comments and suggestions
4. **Final Approval**: Maintainers approve and merge the PR

Sources: [.github/workflows/pre-commit.yaml:1-14](), [.github/workflows/publish-docker-image.yaml:1-61](), [README.md:217-232]()

## Release Process and Deployment

F5-TTS follows an automated release process that integrates with multiple deployment targets.

Release and Deployment Pipeline
```mermaid
flowchart TD
    subgraph "Development"
        dev_work["Development Work"]
        main_merge["Merge to Main"]
        version_tag["Version Tag"]
        release_publish["Publish Release"]
    end
    
    subgraph "Automated Deployment"
        docker_trigger["publish-docker-image.yaml"]
        hf_trigger["sync-hf.yaml"]
        docker_build["Build Docker Image"]
        hf_sync["Sync HF Space"]
    end
    
    subgraph "Deployment Targets"
        ghcr["ghcr.io/swivid/f5-tts"]
        hf_space["Hugging Face Space"]
        hf_refresh["gradio_api/call/refresh"]
    end
    
    dev_work --> main_merge
    main_merge --> docker_trigger
    main_merge --> version_tag
    version_tag --> release_publish
    release_publish --> hf_trigger
    
    docker_trigger --> docker_build
    hf_trigger --> hf_sync
    
    docker_build --> ghcr
    hf_sync --> hf_space
    hf_sync --> hf_refresh
    
    style docker_trigger fill:#f0f0f0
    style hf_trigger fill:#f0f0f0
    style ghcr fill:#f0f0f0
    style hf_space fill:#f0f0f0
```

### Docker Image Publication

The `publish-docker-image.yaml` workflow automatically handles Docker image creation and publication:

1. **Trigger**: Runs on every push to `main` branch
2. **Registry**: Publishes to GitHub Container Registry (`ghcr.io`)
3. **Optimization**: Uses `jlumbroso/free-disk-space@main` to free up runner space
4. **Authentication**: Uses `GITHUB_TOKEN` for registry authentication
5. **Tagging**: Uses `docker/metadata-action` for automatic tag generation

### Hugging Face Space Synchronization

The `sync-hf.yaml` workflow updates the Hugging Face Space demo:

1. **Trigger**: Runs when releases are published
2. **Method**: Sends cURL POST request to refresh endpoint
3. **Authentication**: Uses `REFRESH_PASSWORD` secret
4. **Endpoint**: `https://mrfakename-sync-f5.hf.space/gradio_api/call/refresh`

### Release Artifacts

| Artifact | Location | Purpose |
|----------|----------|---------|
| **Docker Image** | `ghcr.io/swivid/f5-tts` | Production deployment |
| **Python Package** | PyPI (manual) | pip installation |
| **HF Space Demo** | Hugging Face Spaces | Interactive demo |
| **Source Code** | GitHub Releases | Tagged versions |

Sources: [.github/workflows/publish-docker-image.yaml:1-61](), [.github/workflows/sync-hf.yaml:1-17]()

## License Information

F5-TTS uses multiple licenses:

- **Code**: Released under MIT License
- **Pre-trained models**: Licensed under CC-BY-NC license (due to the Emilia training data, which is an in-the-wild dataset)

When contributing, you agree that your contributions will be licensed under the same terms.

Sources: [README.md:259-261]()

## Community Resources

F5-TTS has a growing community of contributors and users. Connect with the community through:

- GitHub Issues and Discussions
- Pull Requests
- The project's official documentation

## Acknowledgment Guidelines

The F5-TTS project acknowledges contributions in several ways:

- Contributors are listed in the README.md
- Significant contributions may be mentioned in release notes
- All contributions, big or small, are valued

When contributing, it's good practice to acknowledge the work of others that your contribution builds upon or relates to.

Sources: [README.md:18](), [README.md:235-247](), [README.md:248-258]()