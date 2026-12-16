<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 9 Repository Information · fetched 2026-11-24 -->

# Repository Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides essential information for developers working with the Dreamer repository, including contribution guidelines, development workflows, and community standards. This covers repository-level processes and requirements rather than code implementation details.

For specific licensing terms and author information, see [License and Authors](#9.1).

## Contributing Guidelines

The Dreamer project follows standard Google open source contribution practices. All contributions require a Contributor License Agreement (CLA) and code review through GitHub pull requests.

### Contributor License Agreement

All contributions must be accompanied by a signed CLA. Contributors retain copyright to their contributions while granting permission for use and redistribution as part of the project. The CLA process is managed through Google's CLA system and typically only needs to be completed once across all Google open source projects.

### Code Review Process

All code submissions, including those from project members, require review before merging. The project uses GitHub's pull request system for code reviews, following standard GitHub workflows for proposing, discussing, and incorporating changes.

**Development Workflow Diagram**

```mermaid
flowchart TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["Clone Fork Locally"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Implement Changes"]
    CODE --> TEST["Run Tests Locally"]
    TEST --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    PR --> CLA["Sign CLA if needed"]
    CLA --> REVIEW["Code Review Process"]
    REVIEW --> APPROVE["Approval by Maintainers"]
    APPROVE --> MERGE["Merge to Main"]
    
    REVIEW --> CHANGES["Request Changes"]
    CHANGES --> CODE
```

Sources: [CONTRIBUTING.md:1-29]()

## Community Standards

The project adheres to Google's Open Source Community Guidelines, which establish standards for respectful collaboration and inclusive participation in the development community.

### Repository Structure for Contributors

Understanding the repository organization helps contributors identify where to make changes and how different components interact during development.

**Repository Organization for Development**

```mermaid
graph TB
    subgraph "Repository Root"
        CONTRIB["CONTRIBUTING.md"]
        README["README.md"]
        LICENSE["LICENSE"]
        SETUP["setup.py"]
    end
    
    subgraph "Source Code"
        DREAMER["dreamer/"]
        INIT["dreamer/__init__.py"]
        CONTROL["dreamer/control/"]
        MODELS["dreamer/models/"]
        NETWORKS["dreamer/networks/"]
        SCRIPTS["dreamer/scripts/"]
        TOOLS["dreamer/tools/"]
        TRAINING["dreamer/training/"]
        DIST["dreamer/distributions/"]
    end
    
    subgraph "Development Files"
        TESTS["tests/"]
        DOCS["docs/"]
        EXAMPLES["examples/"]
    end
    
    CONTRIB --> |"guides"| DREAMER
    README --> |"documents"| DREAMER
    SETUP --> |"installs"| DREAMER
    
    INIT --> CONTROL
    INIT --> MODELS
    INIT --> NETWORKS
    INIT --> SCRIPTS
    INIT --> TOOLS
    INIT --> TRAINING
    INIT --> DIST
```

Sources: [CONTRIBUTING.md:1-29]()

## Development Workflow

### Pull Request Requirements

| Requirement | Description |
|-------------|-------------|
| CLA | Contributor License Agreement must be signed |
| Review | All changes require review by project maintainers |
| Testing | Code should include appropriate tests |
| Documentation | Changes should be documented as needed |
| Guidelines | Must follow Google's Open Source Community Guidelines |

### Code Review Criteria

The code review process evaluates contributions based on:

- **Correctness**: Code functions as intended and handles edge cases appropriately
- **Style**: Follows established coding conventions and formatting standards
- **Architecture**: Changes fit well within the existing system design
- **Testing**: Adequate test coverage for new functionality
- **Documentation**: Clear documentation for complex changes or new features

### Contribution Types

The repository accepts various types of contributions:

- **Bug Fixes**: Corrections to existing functionality
- **Feature Additions**: New capabilities that enhance the system
- **Documentation**: Improvements to code documentation and guides
- **Performance**: Optimizations and efficiency improvements
- **Refactoring**: Code structure improvements without functional changes

**Contribution Process Flow**

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant F as "Fork Repository"
    participant PR as "Pull Request"
    participant R as "Reviewer"
    participant M as "Main Repository"
    
    C->>F: Fork and clone
    C->>F: Create feature branch
    C->>F: Implement changes
    C->>F: Run local tests
    C->>PR: Create pull request
    PR->>R: Notify reviewers
    R->>PR: Review code
    
    alt Changes needed
        R->>C: Request modifications
        C->>F: Make changes
        C->>PR: Update pull request
        PR->>R: Re-review
    else Approved
        R->>M: Approve for merge
        M->>M: Merge changes
    end
```

Sources: [CONTRIBUTING.md:18-23]()

## Repository Maintenance

### Issue Management

The project uses GitHub Issues for tracking bugs, feature requests, and other development tasks. Contributors can participate by:

- Reporting bugs with detailed reproduction steps
- Suggesting new features with clear use cases
- Participating in discussions on existing issues
- Contributing fixes or implementations for open issues

### Release Process

While specific release procedures are not detailed in the available documentation, the project follows standard practices for open source releases with proper versioning and change documentation.

### Community Engagement

The project encourages community participation through:

- **Code Contributions**: Direct improvements to the codebase
- **Issue Reporting**: Identifying and documenting problems
- **Documentation**: Enhancing project documentation
- **Discussion**: Participating in technical discussions and planning

Sources: [CONTRIBUTING.md:27-28]()

---

