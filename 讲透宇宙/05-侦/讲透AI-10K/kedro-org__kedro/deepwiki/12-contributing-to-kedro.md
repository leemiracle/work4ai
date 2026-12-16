<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 12 Contributing to Kedro · fetched 2026-11-19 -->

# Contributing to Kedro

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide for contributing to the Kedro project, covering community participation, governance structure, development processes, and technical standards. Kedro welcomes contributions at all levels, from community engagement to code development and project governance.

For information about using Kedro's CLI commands, see [Command Line Interface](#7). For details about the build system and development tools, see [Development and Build System](#11).

## Community and Getting Started

Kedro is an open-source Python framework hosted by the [LF AI & Data Foundation](https://lfaidata.foundation/) with a vibrant global community of contributors and maintainers.

### Join the Community

```mermaid
graph TB
    subgraph "Community Channels"
        A["Kedro Slack"] --> B["Technical Questions"]
        A --> C["News & Announcements"]
        A --> D["Community Showcases"]
        E["Linen Archive"] --> F["Searchable Discussions"]
        G["GitHub Discussions"] --> H["Feature Requests"]
        G --> I["Bug Reports"]
    end
    
    subgraph "Community Events"
        J["Kedro Coffee Chat"] --> K["Bi-weekly Updates"]
        J --> L["Live Q&A Sessions"]
        J --> M["Community Demos"]
    end
    
    subgraph "Community Content"
        N["awesome-kedro"] --> O["Community Projects"]
        N --> P["Tutorials & Blogs"]
        N --> Q["Video Content"]
    end
    
    A --> J
    B --> E
    C --> J
    O --> A
```

**Kedro Community Ecosystem**

The Kedro community provides multiple channels for engagement, learning, and collaboration across different platforms and formats.

### Community Participation Options

| Activity | Platform | Purpose |
|----------|----------|---------|
| Technical Questions | [Slack](https://slack.kedro.org/) | Get help and share knowledge |
| Showcase Projects | [awesome-kedro](https://github.com/kedro-org/awesome-kedro) | Share community creations |
| Live Discussions | [Kedro Coffee Chat](https://github.com/kedro-org/kedro/wiki/Kedro-Coffee-Chat) | Bi-weekly community calls |
| Discussion Archive | [Linen Archive](https://linen-slack.kedro.org/) | Browse past conversations |

Sources: [README.md:101-121](), [CONTRIBUTING.md:5-9]()

## Types of Contributions

Kedro welcomes diverse forms of contribution beyond code development. Contributors can participate at any level based on their skills and interests.

### Contribution Categories

```mermaid
graph TB
    subgraph "Community Contributions"
        A["Answer Questions"] --> B["Slack Support"]
        A --> C["GitHub Discussions"]
        D["Create Content"] --> E["Blog Posts"]
        D --> F["Tutorials"]
        D --> G["Video Demos"]
        H["Share Projects"] --> I["awesome-kedro PR"]
    end
    
    subgraph "Documentation Contributions"
        J["Fix Typos"] --> K["README Updates"]
        J --> L["Documentation Pages"]
        M["Improve Guides"] --> N["User Documentation"]
        M --> O["API Documentation"]
        M --> P["Tutorial Content"]
    end
    
    subgraph "Code Contributions"
        Q["Bug Reports"] --> R["Issue Creation"]
        Q --> S["Reproduction Cases"]
        T["Bug Fixes"] --> U["Pull Requests"]
        V["Feature Development"] --> W["New Functionality"]
        V --> X["Performance Improvements"]
    end
    
    subgraph "Project Governance"
        Y["Review PRs"] --> Z["Code Review"]
        Y --> AA["Documentation Review"]
        BB["TSC Participation"] --> CC["Technical Decisions"]
        BB --> DD["Project Direction"]
    end
```

**Kedro Contribution Ecosystem**

Contributors can engage across multiple dimensions, from community support to technical development and project governance.

### Getting Started with Contributions

| Contribution Type | Getting Started | Impact Level |
|------------------|----------------|--------------|
| Community Support | Join Slack, answer questions | Immediate |
| Documentation | Fix typos, improve clarity | High visibility |
| Bug Reports | Create detailed issue reports | Development priority |
| Code Development | Fork repo, create PR | Core functionality |
| Content Creation | Write blogs, create tutorials | Community growth |

Sources: [CONTRIBUTING.md:11-15](), [README.md:96-98]()

## Governance and Technical Steering Committee

Kedro operates under a formal governance structure as an incubating project within the LF AI & Data Foundation, a sub-organization of the Linux Foundation.

### Technical Steering Committee Structure

```mermaid
graph TB
    subgraph "LF AI & Data Foundation"
        A["Linux Foundation"] --> B["LF AI & Data"]
        B --> C["Kedro Project"]
    end
    
    subgraph "Project Governance"
        C --> D["Technical Steering Committee"]
        D --> E["Current Maintainers"]
        D --> F["Technical Charter"]
        F --> G["Decision Making Process"]
        F --> H["Membership Criteria"]
    end
    
    subgraph "Maintainer Responsibilities"
        E --> I["Code Review"]
        E --> J["Technical Direction"]
        E --> K["Community Leadership"]
        E --> L["Release Management"]
    end
    
    subgraph "Community to TSC Pipeline"
        M["Community Contributors"] --> N["Regular Contributions"]
        N --> O["Recognition Process"]
        O --> P["TSC Invitation"]
        P --> Q["Maintainer Status"]
    end
    
    Q --> E
```

**Kedro Governance Structure**

The Technical Steering Committee provides project leadership and technical direction, with a clear path for community members to become maintainers.

### Becoming a Maintainer

The path to maintainership involves consistent contribution and community recognition:

| Stage | Requirements | Recognition |
|-------|--------------|-------------|
| Contributor | Submit PRs, engage community | Community participation |
| Regular Contributor | Consistent contributions, code reviews | Established expertise |
| Maintainer Candidate | Technical leadership, community trust | TSC nomination |
| TSC Member | Formal invitation process | Project governance role |

Sources: [CONTRIBUTING.md:17-22]()

## Development Process and Standards

Kedro maintains high standards for code quality, documentation, and testing through established development processes and automated tooling.

### Development Workflow

```mermaid
graph TB
    subgraph "Development Setup"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Install Dependencies"]
        C --> D["uv pip install kedro[dev]"]
    end
    
    subgraph "Development Process"
        E["Create Feature Branch"] --> F["Implement Changes"]
        F --> G["Write Tests"]
        G --> H["Update Documentation"]
        H --> I["Run Quality Checks"]
    end
    
    subgraph "Quality Assurance"
        I --> J["pytest Tests"]
        I --> K["ruff Linting"]
        I --> L["MyPy Type Checking"]
        I --> M["Documentation Build"]
        J --> N["Pre-commit Hooks"]
    end
    
    subgraph "Submission Process"
        N --> O["Create Pull Request"]
        O --> P["CI/CD Pipeline"]
        P --> Q["Code Review"]
        Q --> R["Merge Approval"]
    end
    
    D --> E
    R --> S["Merge to main/develop"]
```

**Kedro Development Workflow**

The development process ensures code quality through automated testing, linting, and peer review before merging contributions.

### Code Quality Standards

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `pytest` | Unit and integration testing | Test-driven development |
| `ruff` | Linting and formatting | Code style enforcement |
| `MyPy` | Static type checking | Type safety validation |
| `pre-commit` | Pre-commit hooks | Quality gate enforcement |
| `MkDocs` | Documentation generation | API and user documentation |

Sources: [README.md:59](), [.readthedocs.yml:17-23]()

## Documentation and Build System

Kedro uses MkDocs for documentation generation with automated build and deployment processes integrated into the development workflow.

### Documentation Infrastructure

```mermaid
graph TB
    subgraph "Documentation Sources"
        A["API Documentation"] --> B["mkdocstrings"]
        C["User Guides"] --> D["Markdown Files"]
        E["Tutorials"] --> F["Step-by-step Guides"]
    end
    
    subgraph "Build System"
        G["mkdocs.yml"] --> H["MkDocs Configuration"]
        H --> I["Documentation Build"]
        I --> J["Static Site Generation"]
    end
    
    subgraph "Deployment Pipeline"
        K[".readthedocs.yml"] --> L["Read the Docs Config"]
        L --> M["Automated Deployment"]
        M --> N["docs.kedro.org"]
    end
    
    subgraph "Quality Assurance"
        O["Documentation Review"] --> P["Technical Accuracy"]
        O --> Q["Style Consistency"]
        O --> R["Link Validation"]
    end
    
    B --> I
    D --> I
    F --> I
    J --> M
    P --> M
```

**Documentation Build and Deployment Pipeline**

The documentation system automatically builds and deploys documentation from source files using MkDocs and Read the Docs integration.

### Build Configuration Details

The documentation build process uses specific tooling and configuration:

- **Build Tool**: MkDocs with mkdocstrings for API documentation
- **Python Version**: 3.9 for consistent builds
- **Deployment**: Read the Docs with automated updates
- **Dependencies**: Installed via `uv pip install .[docs]`

Sources: [.readthedocs.yml:1-32]()

## Contribution Workflow

### Complete Contribution Process

```mermaid
graph TB
    subgraph "Development Phase"
        A["Fork Repository"] --> B["Create Feature Branch"]
        B --> C["Implement Changes"]
        C --> D["Write/Update Tests"]
        D --> E["Update Documentation"]
    end
    
    subgraph "Quality Assurance"
        F["Pre-commit Hooks"] --> G["Linting Checks"]
        G --> H["Style Validation"]
        H --> I["Spell Checking"]
        I --> J["Test Execution"]
    end
    
    subgraph "Submission Process"
        K["Create Pull Request"] --> L["CI/CD Pipeline"]
        L --> M["Merge Gatekeeper"]
        M --> N["Status Check Validation"]
        N --> O["Merge Approval"]
    end
    
    subgraph "Review Process"
        P["Code Review"] --> Q["Documentation Review"]
        Q --> R["Test Coverage Review"]
        R --> S["Architecture Review"]
    end
    
    E --> F
    J --> K
    K --> P
    O --> T["Merge to Main/Develop"]
```

**Complete Contribution Workflow**

The contribution process ensures code quality through automated checks, peer review, and gatekeeper validation before merging to protected branches.

Sources: [.github/workflows/merge-gatekeeper.yml:1-28](), [features/tools.feature:1-12](), [.github/styles/Kedro/ignore.txt:1-52]()