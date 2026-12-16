<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL · page 9 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/bin/build_container.sh](docker/bin/build_container.sh)
- [docker/bin/start_notebook.sh](docker/bin/start_notebook.sh)
- [docker/bin/test.sh](docker/bin/test.sh)
- [docs/source/developer_guide/development_setup.rst](docs/source/developer_guide/development_setup.rst)

</details>



This document provides comprehensive guidance for developers contributing to the FinRL framework. It covers development environment setup, testing infrastructure, CI/CD workflows, and the contribution process from initial setup through pull request submission.

For installation instructions for end users, see [Installation and Setup](#7). For specific development environment setup details, see [Development Environment Setup](#9.1). For testing and CI/CD procedures, see [Testing and CI/CD](#9.2).

## Purpose and Scope

This guide is intended for developers who want to:
- Contribute code to the FinRL framework
- Set up a development environment for FinRL and related repositories  
- Understand the testing infrastructure and CI/CD pipelines
- Follow the branching strategy and contribution workflow
- Submit pull requests following project conventions
- Maintain code quality standards through automated testing

The guide covers development workflows for the core FinRL repository as well as related repositories including ElegantRL and FinRL-Meta, with emphasis on the containerized testing infrastructure and automated validation processes.

## Development Environment Setup

### Multi-Repository Development Structure

FinRL development involves working with multiple interconnected repositories that must be configured to work together seamlessly.

**Repository Dependencies and Setup Flow**
```mermaid
graph TD
    GitHub[GitHub Repositories]
    Local[Local Development Environment]
    
    subgraph "GitHub Forks"
        FinRLFork["FinRL Fork<br/>(your_username/FinRL)"]
        ElegantRLFork["ElegantRL Fork<br/>(your_username/ElegantRL)"]
        FinRLMetaFork["FinRL-Meta Fork<br/>(your_username/FinRL-Meta)"]
    end
    
    subgraph "Local Clone Structure"
        LocalDir["~/ai4finance/"]
        FinRLLocal["~/ai4finance/FinRL/"]
        ElegantRLLocal["~/ai4finance/ElegantRL/"]
        FinRLMetaLocal["~/ai4finance/FinRL-Meta/"]
    end
    
    subgraph "Development Tools"
        Conda["Conda Environment<br/>(ai4finance)"]
        PyCharm["PyCharm IDE<br/>with Sources Root Config"]
        Dependencies["pip install -r requirements.txt"]
    end
    
    GitHub --> FinRLFork
    GitHub --> ElegantRLFork
    GitHub --> FinRLMetaFork
    
    FinRLFork --> FinRLLocal
    ElegantRLFork --> ElegantRLLocal
    FinRLMetaFork --> FinRLMetaLocal
    
    LocalDir --> FinRLLocal
    LocalDir --> ElegantRLLocal
    LocalDir --> FinRLMetaLocal
    
    FinRLLocal --> Conda
    ElegantRLLocal --> Conda
    FinRLMetaLocal --> Conda
    
    Conda --> PyCharm
    Conda --> Dependencies
```

Sources: [docs/source/developer_guide/development_setup.rst:12-34]()

### Step-by-Step Environment Configuration

#### 1. Prerequisites Installation

| Software | Purpose | Version Requirements |
|----------|---------|---------------------|
| Anaconda | Python environment management | Latest stable |
| PyCharm | IDE for development | Community or Professional |
| Git | Version control | Latest stable |

#### 2. Repository Forking and Cloning

The development setup requires forking three repositories and cloning them into a unified directory structure:

```bash
mkdir ~/ai4finance
cd ~/ai4finance
git clone https://github.com/[your_github_username]/FinRL.git
git clone https://github.com/[your_github_username]/ElegantRL.git
git clone https://github.com/[your_github_username]/FinRL-Meta.git
```

Sources: [docs/source/developer_guide/development_setup.rst:28-34]()

#### 3. Conda Environment Creation

```bash
cd ~/ai4finance
conda create --name ai4finance python=3.8
conda activate ai4finance
cd FinRL
pip install -r requirements.txt
```

Sources: [docs/source/developer_guide/development_setup.rst:40-47]()

#### 4. PyCharm IDE Configuration

The IDE must be configured to recognize all three repositories as source roots for proper code navigation and debugging:

**PyCharm Sources Root Configuration**
```mermaid
graph LR
    PyCharm["PyCharm Project"]
    
    subgraph "Sources Root Directories"
        FinRLSrc["FinRL/<br/>Mark as Sources Root"]
        ElegantRLSrc["ElegantRL/<br/>Mark as Sources Root"]
        FinRLMetaSrc["FinRL-Meta/<br/>Mark as Sources Root"]
    end
    
    subgraph "Configuration Steps"
        Interpreter["Set Interpreter:<br/>ai4finance conda env"]
        Terminal["Terminal Access:<br/>ai4finance environment"]
        Dependencies["Install Missing:<br/>pip install packages"]
    end
    
    PyCharm --> FinRLSrc
    PyCharm --> ElegantRLSrc
    PyCharm --> FinRLMetaSrc
    
    PyCharm --> Interpreter
    PyCharm --> Terminal
    PyCharm --> Dependencies
```

Sources: [docs/source/developer_guide/development_setup.rst:55-71]()

## Repository Workflow and Branching Strategy

### Git Branch Structure

FinRL implements a multi-tier branching strategy designed to maintain code stability while enabling continuous development:

**Branch Hierarchy and Workflow**
```mermaid
graph TB
    subgraph "Branch Hierarchy"
        Master["master<br/>(Production Release)"]
        Staging["staging<br/>(Integration Branch)"]
        Feature["feature/branch_xxx<br/>(Development Branches)"]
    end
    
    subgraph "Developer Workflow"
        DevFork["Developer Fork"]
        LocalBranch["Local Feature Branch"]
        PR["Pull Request to staging"]
        Review["Code Review Process"]
        Merge["Merge to staging"]
    end
    
    subgraph "Release Process"
        Test["Testing on staging"]
        Validation["Validation Process"]
        Release["Release to master"]
        Schedule["2-4 Week Cycle"]
    end
    
    Feature --> Staging
    Staging --> Master
    
    DevFork --> LocalBranch
    LocalBranch --> PR
    PR --> Review
    Review --> Merge
    Merge --> Staging
    
    Staging --> Test
    Test --> Validation
    Validation --> Release
    Release --> Master
    Master --> Schedule
```

Sources: [docs/source/developer_guide/development_setup.rst:83-111]()

### Branch Creation and Development Process

#### Creating Development Branches

All development work must be performed on feature branches created from the `staging` branch:

```bash
cd ~/ai4finance/FinRL
git checkout staging
git pull origin staging
git checkout -b feature/branch_xxx
```

**Important**: Never create branches directly from `master` or push directly to `staging` or `master` branches.

Sources: [docs/source/developer_guide/development_setup.rst:75-86]()

#### Repository-Specific Commits

Each commit must be isolated to a single repository to maintain clean version control:

| Requirement | Description |
|-------------|-------------|
| Single Repository | Each commit covers only one repository (FinRL, ElegantRL, or FinRL-Meta) |
| Targeted Pushes | Use PyCharm's repository selection during push operations |
| Clean History | Avoid commits spanning multiple repositories |

Sources: [docs/source/developer_guide/development_setup.rst:92-98]()

## Code Contribution Process

### Pull Request Submission Workflow

**PR Submission and Review Process**
```mermaid
graph TD
    subgraph "Development Phase"
        LocalWork["Local Development<br/>feature/branch_xxx"]
        Commits["Create Commits<br/>(single repository only)"]
        Testing["Local Testing<br/>and Validation"]
    end
    
    subgraph "Submission Phase"
        Push["git push origin<br/>feature/branch_xxx"]
        CreatePR["Create Pull Request<br/>to staging branch"]
        PRTemplate["Follow PR Template<br/>and Guidelines"]
    end
    
    subgraph "Review Phase"
        CodeReview["Code Review<br/>by Maintainers"]
        Feedback["Address Feedback<br/>and Comments"]
        Approval["PR Approval<br/>and Merge"]
    end
    
    subgraph "Integration Phase"
        StagingMerge["Merge to staging"]
        ContinuousTest["Continuous Testing<br/>on staging"]
        MasterMerge["Manager Merge<br/>staging to master"]
    end
    
    LocalWork --> Commits
    Commits --> Testing
    Testing --> Push
    Push --> CreatePR
    CreatePR --> PRTemplate
    
    PRTemplate --> CodeReview
    CodeReview --> Feedback
    Feedback --> Approval
    Approval --> StagingMerge
    
    StagingMerge --> ContinuousTest
    ContinuousTest --> MasterMerge
```

Sources: [docs/source/developer_guide/development_setup.rst:89-111]()

### Pull Request Requirements

#### Target Branch Selection

| Action | Target Branch | Rationale |
|--------|---------------|-----------|
| Feature PRs | `staging` | Integration testing and validation |
| Bug Fixes | `staging` | Consistent review process |
| Documentation | `staging` | Maintain documentation currency |
| **Never** | `master` | Reserved for stable releases |

#### PR Submission Checklist

- [ ] Branch created from latest `staging`
- [ ] Commits isolated to single repository
- [ ] Local testing completed
- [ ] Code follows project standards
- [ ] Documentation updated if necessary
- [ ] PR targets `staging` branch

Sources: [docs/source/developer_guide/development_setup.rst:103-106]()

## Release Management

### Staging to Master Workflow

The promotion from `staging` to `master` follows a controlled release process managed by repository maintainers:

**Release Cycle and Validation**
```mermaid
graph LR
    subgraph "Staging Validation"
        StagingTest["Comprehensive Testing<br/>on staging branch"]
        StabilityCheck["Stability Verification<br/>over time"]
        FeatureValidation["Feature Validation<br/>and Integration Tests"]
    end
    
    subgraph "Release Preparation"
        LocalValidation["Manager Downloads<br/>master branch locally"]
        MergePrep["Prepare Merge<br/>staging to master"]
        RiskAssessment["Risk Assessment<br/>and Validation"]
    end
    
    subgraph "Release Execution"
        MasterMerge["Merge staging<br/>to master"]
        TagRelease["Tag Release<br/>Version"]
        Documentation["Update Release<br/>Documentation"]
    end
    
    StagingTest --> StabilityCheck
    StabilityCheck --> FeatureValidation
    FeatureValidation --> LocalValidation
    
    LocalValidation --> MergePrep
    MergePrep --> RiskAssessment
    RiskAssessment --> MasterMerge
    
    MasterMerge --> TagRelease
    TagRelease --> Documentation
```

### Release Schedule

| Phase | Duration | Responsibility |
|-------|----------|----------------|
| Development | Continuous | Contributors |
| Staging Integration | Ongoing | Automated + Review |
| Stability Testing | 2-4 weeks | Maintainers |
| Master Release | Scheduled | Repository Managers |

Sources: [docs/source/developer_guide/development_setup.rst:108-111]()

## Development Best Practices

### Code Organization Standards

When working with the FinRL codebase, developers should follow established patterns for code organization and component integration.

### Testing Requirements

Before submitting pull requests, ensure:

1. **Local Testing**: All modified code runs without errors in your local environment
2. **Integration Testing**: Changes work correctly with existing components
3. **Dependency Verification**: All required packages are properly specified
4. **Documentation Updates**: Code changes are reflected in documentation

### IDE Configuration Standards

| Configuration | Requirement | Purpose |
|---------------|-------------|---------|
| Python Interpreter | `ai4finance` conda environment | Consistent dependency management |
| Sources Root | All three repositories marked | Proper code navigation and imports |
| Terminal Environment | `ai4finance` active | Consistent command execution |
| Package Installation | Complete requirements.txt | All dependencies available |

Sources: [docs/source/developer_guide/development_setup.rst:55-71]()

This development guide ensures consistent, high-quality contributions to the FinRL framework while maintaining the stability and reliability of the codebase through proper workflow management and testing procedures.

---

