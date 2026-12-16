<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 10 Contributing and Extending Fabric · fetched 2026-11-19 -->

# Contributing and Extending Fabric

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/docs.go](docs/docs.go)
- [docs/swagger.json](docs/swagger.json)
- [docs/swagger.yaml](docs/swagger.yaml)
- [internal/plugins/ai/dryrun/dryrun_test.go](internal/plugins/ai/dryrun/dryrun_test.go)
- [internal/server/models.go](internal/server/models.go)
- [internal/server/youtube.go](internal/server/youtube.go)

</details>



## Purpose and Scope

This document serves as the high-level entry point for developers wishing to contribute to the Fabric ecosystem or extend its core functionality. Fabric is designed with modularity in mind, allowing for the addition of new AI prompts (`Patterns`), provider integrations (`Vendors`), and functional extensions.

The project enforces strict guidelines for contributions to ensure maintainability, focusing on focused PRs, mandatory automated changelog generation via `generate_changelog` [docs/CONTRIBUTING.md:77-84](), and keeping REST API documentation synchronized using Swagger annotations [docs/CONTRIBUTING.md:168-202](). Contributors are expected to follow established project architecture, adhere to standard Go conventions, and maintain professional coding standards [docs/CONTRIBUTING.md:28-34]().

This page provides an overview of the architecture and contribution workflows. For detailed technical implementation guides, please refer to the child pages linked below.

Sources: [docs/CONTRIBUTING.md:1-20](), [docs/CONTRIBUTING.md:77-84](), [docs/CONTRIBUTING.md:168-202]()

---

## System Extension Architecture

Fabric's extensibility is rooted in its decoupled architecture, where modular plugins and handlers manage data flow from user input to AI responses. 

### Bridging Natural Language to Code Entities

The following diagrams illustrate how high-level user intents map to specific Go structures, configuration files, and system components.

Title: "Natural Language to Issue Templates"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Report_a_bug"]
        B["Submit_feature_request"]
        C["Ask_question"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        D["bug.yml"]
        E["feature-request.yml"]
        F["question.yml"]
        G["IssueLabels"]
        H["GitHubIssues"]
    end

    A --> D
    B --> E
    C --> F
    D -->|"labels: bug"| G
    E -->|"labels: enhancement"| G
    F -->|"labels: question"| G
    G -->|"populates"| H
```
Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-4](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-4](), [.github/ISSUE_TEMPLATE/question.yml:1-4]()

Title: "Contribution Flow Entity Space"
```mermaid
graph LR
    subgraph "ContributionInputs"
        PR["pull_request_template.md"]
        INC["incoming/*.txt"]
    end

    subgraph "ProcessingTools"
        GC["generate_changelog"]
        SUM["SummarizeVersionContent"]
        WALK["git.Walker"]
    end

    subgraph "Outputs"
        CL["CHANGELOG.md"]
        REL["GitHubRelease"]
        CDB["changelog.db"]
    end

    PR -->|"triggers"| GC
    INC -->|"input to"| GC
    GC -->|"uses"| WALK
    GC -->|"calls"| SUM
    SUM -->|"updates"| CL
    GC -->|"caches in"| CDB
    CL -->|"published as"| REL
```
Sources: [docs/CONTRIBUTING.md:77-95](), [.github/pull_request_template.md:1-12]()

---

## Extension Sub-Topics

### Development Workflow
Covers the core contribution process, PR lifecycle management using [.github/pull_request_template.md:1-12](), changelog entry requirements via the changelog generator tool [docs/CONTRIBUTING.md:77-84](), Swagger API documentation updates [docs/CONTRIBUTING.md:168-202](), and issue template integrations [.github/ISSUE_TEMPLATE/bug.yml:1-33]().

For details, see [Development Workflow](#10.1).

Sources: [.github/pull_request_template.md:1-12](), [.github/ISSUE_TEMPLATE/bug.yml:1-33](), [docs/CONTRIBUTING.md:77-84](), [docs/CONTRIBUTING.md:168-202]()

### Creating and Contributing Patterns
Guides developers through authoring new AI patterns following standard template structures (`system.md`), implementing prompt-engineering best practices, and validating prompts against system requirements [docs/CONTRIBUTING.md:133-160]().

For details, see [Creating and Contributing Patterns](#10.2).

Sources: [docs/CONTRIBUTING.md:133-160]()

### Adding AI Vendor Plugins
Details the implementation mechanics for new AI provider plugins adhering to the `ai.Vendor` interface and `PluginBase` structural pattern across supported vendors.

For details, see [Adding AI Vendor Plugins](#10.3).

Sources: [docs/CONTRIBUTING.md:1-15](), [internal/server/models.go:8-18]()

### Extension System Development
Documents the extension components (`ExtensionRegistry`, `ExtensionManager`, `ExtensionExecutor`), YAML configuration schemas, shell-escaping security safeguards, and template engine integration.

For details, see [Extension System Development](#10.4).

Sources: [docs/CONTRIBUTING.md:26-45]()

### Code Quality and Standards
Outlines coding standards, linting rules, security considerations including path traversal guards and shell injection fixes, file permissions handling, and the Docker/Nix-based development environment setup [docs/CONTRIBUTING.md:26-34]().

For details, see [Code Quality and Standards](#10.5).

Sources: [docs/CONTRIBUTING.md:26-34]()

---

