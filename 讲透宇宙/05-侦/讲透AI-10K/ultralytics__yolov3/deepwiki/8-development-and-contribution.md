<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/yolov3 · page 8 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/workflows/ci-testing.yml](.github/workflows/ci-testing.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/merge-main-into-prs.yml](.github/workflows/merge-main-into-prs.yml)
- [data/ImageNet.yaml](data/ImageNet.yaml)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the YOLOv3 project. It covers the development workflow, testing procedures, continuous integration, and Docker usage. For specific information about CI/CD and testing, see [CI/CD and Testing](#8.1). For Docker and containerization details, see [Docker and Containerization](#8.2).

## Contribution Workflow

The YOLOv3 repository follows a standard GitHub workflow for contributions with some specific requirements for the Ultralytics project.

```mermaid
flowchart TD
    subgraph "Preparation"
        fork["Fork Repository"] --> clone["Clone Repository"]
        clone --> branch["Create Feature Branch"]
    end
    
    subgraph "Development"
        branch --> develop["Implement Changes"]
        develop --> test["Run Local Tests"]
        test --> format["Ensure Code Formatting"]
    end
    
    subgraph "Submission"
        format --> push["Push to Fork"]
        push --> pr["Create Pull Request"]
        pr --> cla["Sign CLA"]
        cla --> review["Code Review"]
    end
    
    subgraph "Validation"
        review --> ci["CI Tests Run"]
        ci --> pass{Tests Pass?}
        pass -->|Yes| merge["Merge PR"]
        pass -->|No| fix["Fix Issues"]
        fix --> push
    end
    
    classDef primary stroke-width:2px;
    class develop,test,cla,ci,merge primary;
```

Sources: [.github/workflows/cla.yml](), [.github/workflows/ci-testing.yml](), [.github/workflows/format.yml]()

### Setting Up Your Development Environment

1. **Fork the Repository**: Create your own fork of the YOLOv3 repository
2. **Clone the Repository**: Clone your fork to your local machine
3. **Install Requirements**: Install the necessary dependencies

```bash
# Clone repository
git clone https://github.com/YOUR-USERNAME/yolov3.git
cd yolov3

# Install dependencies
pip install -r requirements.txt
```

### Making Changes

1. Create a feature branch for your changes
2. Implement your changes according to the code standards
3. Test your changes locally before submitting a PR

### Pull Request Process

1. Push your changes to your fork
2. Submit a pull request to the main repository
3. Sign the Contributor License Agreement (CLA)
4. Address any feedback from reviewers
5. Once approved and tests pass, your contribution will be merged

Sources: [.github/workflows/cla.yml](), [.github/ISSUE_TEMPLATE/feature-request.yml]()

## Code Standards and Formatting

Ultralytics maintains strict code formatting standards that are automatically enforced via GitHub Actions.

```mermaid
flowchart LR
    subgraph "Code Formatting"
        pr["PR Submitted"] --> format["Ultralytics Actions"]
        format --> python["Python Code<br>Formatting"]
        format --> docs["Docstring<br>Formatting"]
        format --> yml["YAML/JSON/MD<br>Formatting"]
        format --> spell["Spelling Check"]
        
        python & docs & yml & spell --> summary["PR Summary<br>with GPT4o"]
        summary --> updated["Formatted PR"]
    end
    
    classDef primary stroke-width:2px;
    class format,python,updated primary;
```

Sources: [.github/workflows/format.yml]()

The formatting workflow includes:

1. **Python Code Formatting**: Ensures consistent Python code style
2. **Documentation**: Standardizes docstrings and comments
3. **YAML/JSON/Markdown**: Formats configuration files and documentation
4. **Spelling Checks**: Ensures correct spelling throughout the codebase

When you submit a PR, GitHub Actions will automatically apply these formatting rules to your code. If changes are needed, the action will commit the formatted code to your PR.

## Continuous Integration

YOLOv3 uses a comprehensive CI system to ensure code quality and functionality across different environments.

```mermaid
flowchart TD
    subgraph "CI Process"
        pr["Pull Request/Push"] --> matrix["Build Matrix"]
        
        subgraph "Test Environments"
            matrix --> os["Operating Systems<br>Ubuntu, Windows"]
            matrix --> python["Python Versions<br>3.8, 3.9, 3.11"]
            matrix --> torch["Torch Versions<br>Latest, 1.8.0"]
        end
        
        os & python & torch --> tests
        
        subgraph "Tests"
            tests --> detect["Detection Tests"]
            tests --> segment["Segmentation Tests"]
            tests --> classify["Classification Tests"]
            tests --> export["Export Tests"]
            tests --> hub["Hub Tests"]
        end
        
        detect & segment & classify & export & hub --> results["Test Results"]
        results --> notify{Notify on Failure}
    end
    
    classDef primary stroke-width:2px;
    class tests,detect,segment,classify primary;
```

Sources: [.github/workflows/ci-testing.yml]()

The CI workflow tests:

1. **Multiple Environments**:
   - Operating Systems: Ubuntu and Windows
   - Python Versions: 3.8, 3.9, and 3.11
   - Torch Versions: Latest and legacy (1.8.0)

2. **Functionality Testing**:
   - Detection: Training, validation, and inference
   - Segmentation: Training, validation, and prediction
   - Classification: Training, validation, and prediction
   - Export: Model export to various formats
   - Hub: PyTorch Hub functionality

All PRs must pass these tests before they can be merged into the main branch.

## Docker Development

YOLOv3 provides Docker support for development and deployment. The project maintains multiple Docker images for different use cases.

```mermaid
flowchart TD
    subgraph "Docker Images"
        build["Docker Build"] --> gpu["GPU Image<br>ultralytics/yolov3:latest"]
        build --> cpu["CPU Image<br>ultralytics/yolov3:latest-cpu"]
        build --> arm["ARM64 Image<br>ultralytics/yolov3:latest-arm64"]
    end
    
    subgraph "Usage"
        gpu --> training["Model Training"]
        cpu --> inference["CPU Inference"]
        arm --> edge["Edge Devices"]
    end
    
    subgraph "CI/CD"
        push["Push to master"] --> workflow["Docker Workflow"]
        workflow --> build
        gpu & cpu & arm --> dockerhub["DockerHub<br>ultralytics/yolov3"]
    end
    
    classDef primary stroke-width:2px;
    class build,gpu,cpu,arm primary;
```

Sources: [.github/workflows/docker.yml](), [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64]()

### Using Docker for Development

You can use Docker to create a consistent development environment:

```bash
# Run GPU container
docker run --ipc=host -it --gpus all ultralytics/yolov3:latest

# Run CPU container
docker run -it ultralytics/yolov3:latest-cpu
```

### Building Docker Images Locally

```bash
# Build GPU image
docker build -t ultralytics/yolov3:local -f utils/docker/Dockerfile .

# Build CPU image
docker build -t ultralytics/yolov3:local-cpu -f utils/docker/Dockerfile-cpu .
```

## Issue Guidelines

When reporting issues or requesting features, please use the provided templates:

### Types of Issues

1. **Bug Reports**: Use the bug report template for reporting issues
2. **Feature Requests**: Use the feature request template for suggesting enhancements
3. **Questions**: Use the question template for general inquiries

### Best Practices for Issue Reporting

1. **Search First**: Check existing issues to avoid duplicates
2. **Be Specific**: Provide clear descriptions and steps to reproduce
3. **Include Information**: Add system details, logs, and screenshots
4. **Minimal Example**: Provide a minimal reproducible example

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml](), [.github/ISSUE_TEMPLATE/feature-request.yml](), [.github/ISSUE_TEMPLATE/question.yml]()

## Maintenance and PR Management

The repository includes automated tools to help maintain PRs and ensure they stay up-to-date with the main branch.

```mermaid
flowchart LR
    subgraph "PR Maintenance"
        merge["Main Branch Updated"] --> workflow["PR Update Workflow"]
        workflow --> check["Check PR Status"]
        check --> behind{PR Behind Main?}
        behind -->|Yes| update["Update PR Branch"]
        behind -->|No| skip["Skip Update"]
    end
    
    classDef primary stroke-width:2px;
    class workflow,update primary;
```

Sources: [.github/workflows/merge-main-into-prs.yml]()

This automated system helps:

1. Keep PRs up-to-date with the latest changes in the main branch
2. Reduce merge conflicts
3. Ensure changes are tested against the latest codebase

## License Compliance

All contributions to YOLOv3 must comply with the Ultralytics AGPL-3.0 License. Contributors are required to sign the Contributor License Agreement (CLA) before their PRs can be merged.

The CLA signing process is automated through GitHub Actions and will be triggered when you submit a PR. You'll receive a comment on your PR with instructions for signing the CLA.

Sources: [.github/workflows/cla.yml]()

## Additional Resources

- **Documentation**: Comprehensive docs are available at https://docs.ultralytics.com/
- **Community Forum**: Ask questions on the Ultralytics Community Forum
- **Discord**: Join the Ultralytics Discord for real-time assistance

Sources: [.github/ISSUE_TEMPLATE/config.yml]()

---

