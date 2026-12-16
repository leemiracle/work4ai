<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 8 Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.travis.yml](.travis.yml)

</details>



This page provides comprehensive information for developers who want to contribute to the GymFC project. It covers the development environment setup, continuous integration pipeline, build processes, and contribution guidelines. For information about using GymFC environments and training, see [Training and Examples](#6). For installation instructions, see [Installation](#2.1).

## Development Environment Overview

GymFC uses a sophisticated development pipeline that integrates Docker containerization, Travis CI for automated testing, and standardized issue templates for community contributions. The development workflow is designed to ensure code quality and consistency across different environments.

### Development Pipeline Architecture

```mermaid
graph TD
    Developer["Developer"] --> LocalDev["Local Development"]
    Developer --> IssueTemplate["GitHub Issue Templates"]
    
    LocalDev --> BuildSystem["Build System"]
    LocalDev --> Testing["Local Testing"]
    
    IssueTemplate --> BugReport["bug_report.md"]
    IssueTemplate --> FeatureRequest["feature_request.md"]
    
    BuildSystem --> GitPush["git push"]
    GitPush --> TravisCI[".travis.yml"]
    
    TravisCI --> DockerPull["docker pull wil3/gymfc:testing"]
    DockerPull --> DockerRun["docker run"]
    DockerRun --> PipInstall["pip3 install ."]
    
    Testing --> UnitTests["Unit Tests"]
    Testing --> IntegrationTests["Integration Tests"]
    
    BugReport --> IssueTracking["GitHub Issues"]
    FeatureRequest --> IssueTracking
    IssueTracking --> ReviewProcess["Code Review"]
    ReviewProcess --> Merge["Merge to Main"]
```

Sources: [.travis.yml:1-17](), [.github/ISSUE_TEMPLATE/bug_report.md:1-36](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

## Continuous Integration Pipeline

The GymFC project uses Travis CI for automated building and testing. The CI pipeline is configured to handle the complex requirements of building both Python packages and Gazebo C++ plugins within a containerized environment.

### Travis CI Configuration

The Travis CI setup uses Docker to provide a consistent build environment that can handle the extended build times required for compiling Gazebo plugins and dependencies.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `sudo` | `required` | Docker container access |
| `language` | `generic` | Multi-language support |
| `dist` | `bionic` | Ubuntu 18.04 LTS |
| `services` | `docker` | Container-based builds |

The build process follows these key steps:

1. **Docker Image Pull**: Uses pre-built `wil3/gymfc:testing` image containing all dependencies
2. **Volume Mount**: Mounts the Travis build directory to `/tmp/gymfc` in container
3. **Package Installation**: Executes `pip3 install .` within the container environment

### CI Build Flow

```mermaid
sequenceDiagram
    participant Travis as "Travis CI"
    participant Docker as "Docker Hub"
    participant Container as "Build Container"
    participant GymFC as "GymFC Package"
    
    Travis->>Docker: "docker pull wil3/gymfc:testing"
    Docker-->>Travis: "Pull complete"
    
    Travis->>Container: "docker run -v $TRAVIS_BUILD_DIR:/tmp/gymfc"
    Container->>Container: "cd /tmp/gymfc"
    Container->>GymFC: "pip3 install ."
    
    GymFC->>Container: "Build plugins"
    GymFC->>Container: "Install Python package"
    Container-->>Travis: "Build result"
```

Sources: [.travis.yml:4-15]()

The Travis configuration specifically addresses the challenge of extended build times by using Docker containers, as noted in the comment: "We need the docker container because we want to use the same running environment for the build and this can take over an hour exceeding the travis build timeout."

## Issue Templates and Contributing Process

GymFC provides structured issue templates to ensure consistent and actionable bug reports and feature requests. These templates guide contributors through providing the necessary information for effective issue resolution.

### Bug Report Template Structure

The bug report template enforces a systematic approach to issue reporting:

| Section | Required Information |
|---------|---------------------|
| **Prerequisites** | Ubuntu 18.04 verification, installation verification |
| **Description** | Clear bug description |
| **Steps to Reproduce** | Command-by-command reproduction with output |
| **Expected Behavior** | Expected vs actual behavior |
| **Additional Context** | Supplementary information |

Key requirements include:
- **Platform Verification**: Must be running Ubuntu 18.04
- **Installation Verification**: Must follow official installation instructions
- **Output Format**: Command output must be in fenced code blocks, not images
- **Searchability**: Text-based output enables issue search and resolution

### Contributing Guidelines

```mermaid
flowchart TD
    Start["New Contributor"] --> CheckIssue["Check Existing Issues"]
    CheckIssue --> IssueExists{"Issue Exists?"}
    
    IssueExists -->|Yes| CommentIssue["Comment on Issue"]
    IssueExists -->|No| CreateIssue["Create New Issue"]
    
    CreateIssue --> BugOrFeature{"Bug or Feature?"}
    BugOrFeature -->|Bug| BugTemplate["Use bug_report.md"]
    BugOrFeature -->|Feature| FeatureTemplate["Use feature_request.md"]
    
    BugTemplate --> FillTemplate["Fill Prerequisites & Steps"]
    FeatureTemplate --> DescribeSolution["Describe Solution"]
    
    FillTemplate --> SubmitIssue["Submit Issue"]
    DescribeSolution --> SubmitIssue
    CommentIssue --> SubmitIssue
    
    SubmitIssue --> Discussion["Community Discussion"]
    Discussion --> ApprovedWork{"Approved for Work?"}
    
    ApprovedWork -->|Yes| CreatePR["Create Pull Request"]
    ApprovedWork -->|No| Revise["Revise Proposal"]
    Revise --> Discussion
    
    CreatePR --> CodeReview["Code Review"]
    CodeReview --> Merge["Merge to Main"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-35](), [.github/ISSUE_TEMPLATE/feature_request.md:10-20]()

### Feature Request Process

Feature requests follow a structured evaluation process:

1. **Problem Definition**: Clear articulation of the problem being solved
2. **Solution Description**: Detailed explanation of the proposed solution
3. **Alternative Analysis**: Consideration of alternative approaches
4. **Context Provision**: Additional supporting information

The template specifically asks contributors to:
- Describe the problem with concrete examples
- Propose specific solutions rather than vague requests
- Consider and document alternative approaches
- Provide sufficient context for evaluation

## Development Best Practices

### Code Quality Standards

Based on the issue templates and CI configuration, GymFC maintains these development standards:

- **Environment Consistency**: All development must be verified on Ubuntu 18.04
- **Documentation**: All code changes must include appropriate documentation
- **Testing**: Changes must pass existing tests and include new tests where applicable
- **Reproducibility**: Issues must be reproducible with clear step-by-step instructions

### Development Workflow

The recommended development workflow integrates with the existing CI/CD pipeline:

1. **Local Setup**: Ensure Ubuntu 18.04 environment with proper dependencies
2. **Issue Creation**: Use appropriate issue template for bugs or features
3. **Development**: Make changes following existing code patterns
4. **Testing**: Verify changes work with local testing
5. **Submission**: Submit pull request referencing relevant issues
6. **CI Validation**: Allow Travis CI to validate the build
7. **Review**: Participate in code review process

Sources: [.travis.yml:1-17](), [.github/ISSUE_TEMPLATE/bug_report.md:14](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

---

