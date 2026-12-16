<!-- source: DeepWiki mcp.deepwiki.com · repo lukasmasuch/best-of-ml-python · page 4 Contributing Guide · fetched 2026-11-17 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidance for contributors to the Best-of ML Python repository. It covers the complete workflow for adding new projects, updating existing entries, and adhering to community standards. All contributions are made by modifying the [projects.yaml]() file, never the generated [README.md]() directly.

For information about the automated update system that processes contributions, see [Automation System](#2). For details about project quality scoring, see [Quality Scoring System](#1.2).

---

## Contribution Pathways

The repository supports two primary contribution methods: opening GitHub issues using standardized templates, or directly submitting pull requests with modifications to [projects.yaml](). Both pathways ultimately result in updates to the project database.

```mermaid
graph TB
    CONTRIB["👤 Contributor"]
    
    subgraph "Via GitHub Issue"
        ISSUE_NEW["Open Issue:<br/>Suggest Project Template"]
        ISSUE_UPDATE["Open Issue:<br/>Update Project Template"]
        MAINTAINER["🔍 Maintainer Review"]
        MAINTAINER_EDIT["✏️ Maintainer Edits projects.yaml"]
    end
    
    subgraph "Via Pull Request"
        FORK["Fork Repository"]
        EDIT_YAML["Edit projects.yaml"]
        PR["Submit Pull Request"]
        PR_TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md<br/>Checklist Validation"]
        AUTO_CHECK["Automated Checks"]
        MERGE["✅ Merge to main"]
    end
    
    subgraph "Post-Contribution"
        WEEKLY["⏰ Weekly Update Workflow<br/>Thursdays 2PM UTC"]
        GENERATOR["best-of-generator<br/>Collects Metrics"]
        README_UPDATE["📄 README.md Generated"]
    end
    
    CONTRIB --> ISSUE_NEW
    CONTRIB --> ISSUE_UPDATE
    CONTRIB --> FORK
    
    ISSUE_NEW --> MAINTAINER
    ISSUE_UPDATE --> MAINTAINER
    MAINTAINER --> MAINTAINER_EDIT
    
    FORK --> EDIT_YAML
    EDIT_YAML --> PR
    PR --> PR_TEMPLATE
    PR_TEMPLATE --> AUTO_CHECK
    AUTO_CHECK --> MERGE
    MAINTAINER_EDIT --> MERGE
    
    MERGE --> WEEKLY
    WEEKLY --> GENERATOR
    GENERATOR --> README_UPDATE
```

**Contribution Flow**: Contributors can suggest projects via standardized issue templates on the GitHub issue tracker, or directly modify `projects.yaml` and submit a pull request. The PR template enforces validation checks. Once merged, contributions are processed during the next weekly automated update cycle.

Sources: [CONTRIBUTING.md:15-43](), [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

---

## Adding New Projects

### Submission Guidelines

Projects must meet the following criteria before submission:

1. **Uniqueness Check**: Search [projects.yaml](), [README.md](), and existing issues to verify the project hasn't already been added
2. **Single Project Per Submission**: Each issue or pull request should add exactly one project
3. **Title Format**: Use `Add project: project-name` for issue/PR titles
4. **Category Assignment**: Assign to an existing category or use `Others` category if no fit exists
5. **YAML-Only Modifications**: Never edit [README.md]() directly; all changes go in [projects.yaml]()

### Via GitHub Issue

Use the "Suggest Project" issue template available at the [issue creation page](https://github.com/ml-tooling/best-of-ml-python/issues/new/choose). The template requests:

- Project name
- GitHub repository URL
- Brief description
- Suggested category
- Package manager identifiers (PyPI, Conda, etc.)

Sources: [CONTRIBUTING.md:17-19](), [CONTRIBUTING.md:22-36]()

### Via Pull Request

Direct pull request submission allows immediate modification of [projects.yaml](). The file can be edited via the [GitHub UI](https://github.com/ml-tooling/best-of-ml-python/edit/main/projects.yaml) or local clone.

**Example Project Entry**:

```yaml
- name: Tensorflow
  github_id: tensorflow/tensorflow
  pypi_id: tensorflow
  conda_id: tensorflow
  labels: ["tensorflow"]
  category: ml-frameworks
```

The minimal required fields are `name` and `github_id`. All other properties are optional but enhance metric collection.

Sources: [CONTRIBUTING.md:20-33]()

---

## Project Properties Reference

The [projects.yaml]() file uses a structured schema to define each project. Properties are categorized by purpose: identification, categorization, and package manager integration.

```mermaid
graph TB
    subgraph "projects.yaml Entry"
        ENTRY["Project Entry"]
    end
    
    subgraph "Required Properties"
        NAME["name: string<br/>Unique identifier"]
        GITHUB["github_id: string<br/>user/repo format"]
    end
    
    subgraph "Categorization"
        CATEGORY["category: string<br/>Category ID from projects.yaml"]
        LABELS["labels: list<br/>Tag associations"]
    end
    
    subgraph "Package Manager IDs"
        PYPI["pypi_id: string<br/>PyPI package name"]
        CONDA["conda_id: string<br/>channel/package or package"]
        NPM["npm_id: string<br/>npm package name"]
        DOCKER["dockerhub_id: string<br/>Docker Hub image"]
        MAVEN["maven_id: string<br/>groupId:artifactId"]
    end
    
    subgraph "External Processing"
        GENERATOR["best-of-generator"]
        API_CALLS["API Requests:<br/>GitHub API<br/>PyPI JSON API<br/>Anaconda API<br/>Docker Hub API<br/>npm Registry API<br/>Maven Search API"]
    end
    
    ENTRY --> NAME
    ENTRY --> GITHUB
    ENTRY --> CATEGORY
    ENTRY --> LABELS
    ENTRY --> PYPI
    ENTRY --> CONDA
    ENTRY --> NPM
    ENTRY --> DOCKER
    ENTRY --> MAVEN
    
    GITHUB --> GENERATOR
    PYPI --> GENERATOR
    CONDA --> GENERATOR
    NPM --> GENERATOR
    DOCKER --> GENERATOR
    MAVEN --> GENERATOR
    
    GENERATOR --> API_CALLS
```

**Property-to-API Mapping**: Each package manager ID in `projects.yaml` triggers API calls during the weekly update. The `best-of-generator` uses these IDs to fetch metrics from external platforms.

### Complete Property Schema

| Property | Required | Description | Example |
|----------|----------|-------------|---------|
| `name` | ✅ Yes | Unique project name on the list | `"Tensorflow"` |
| `github_id` | ✅ Yes | GitHub repository in `user/repo` format | `"tensorflow/tensorflow"` |
| `category` | ❌ No | Category ID; defaults to `Others` if omitted | `"ml-frameworks"` |
| `labels` | ❌ No | List of label IDs for cross-category tagging | `["tensorflow", "deep-learning"]` |
| `pypi_id` | ❌ No | Python Package Index identifier | `"tensorflow"` |
| `conda_id` | ❌ No | Conda package; prefix with channel if needed | `"conda-forge/tensorflow"` |
| `npm_id` | ❌ No | Node Package Manager identifier | `"@tensorflow/tfjs"` |
| `dockerhub_id` | ❌ No | Docker Hub repository | `"tensorflow/tensorflow"` |
| `maven_id` | ❌ No | Maven Central artifact in `groupId:artifactId` format | `"org.tensorflow:tensorflow-core-api"` |

For additional package managers (Homebrew, APT, Snap, Helm), refer to the [best-of-generator documentation](https://github.com/best-of-lists/best-of-generator#project-properties) for the complete and current list of supported properties.

Sources: [CONTRIBUTING.md:51-102]()

---

## Updating Existing Projects

### Update Workflow

Project updates follow the same pathways as additions: either via GitHub issue using the "Update Project" template or direct pull request to [projects.yaml]().

**Update Guidelines**:

1. **Single Project Per Submission**: Each issue or pull request updates exactly one project
2. **Title Format**: Use `Update project: project-name` for issue/PR titles
3. **YAML-Only Modifications**: Edit [projects.yaml]() only, never [README.md]()
4. **Property Changes**: Update any project property (add package IDs, change category, modify labels)

Common update scenarios:
- Adding missing package manager identifiers
- Correcting GitHub repository URLs
- Reassigning to more appropriate categories
- Adding or removing labels
- Fixing typos in project names

Sources: [CONTRIBUTING.md:38-49]()

---

## Pull Request Validation

The repository enforces validation through [.github/PULL_REQUEST_TEMPLATE.md](). Contributors must complete a checklist before submission.

### PR Template Structure

```mermaid
graph TB
    PR["Pull Request Opened"]
    
    subgraph "Change Type Selection"
        TYPE_ADD["Add a project"]
        TYPE_UPDATE["Update a project"]
        TYPE_REMOVE["Remove a project"]
        TYPE_CATEGORY["Add/update category"]
        TYPE_CONFIG["Change configuration"]
        TYPE_DOCS["Documentation"]
        TYPE_OTHER["Other"]
    end
    
    subgraph "Validation Checklist"
        CHECK_CONTRIB["Read CONTRIBUTING.md"]
        CHECK_README["Not modified README.md"]
        CHECK_YAML["Modified projects.yaml only"]
    end
    
    subgraph "Automated Validation"
        GH_ACTIONS["GitHub Actions<br/>Format Validation"]
        FILE_CHECK["File Change Detection"]
    end
    
    subgraph "Review Status"
        APPROVED["✅ Approved"]
        CHANGES_REQ["❌ Changes Requested"]
    end
    
    PR --> TYPE_ADD
    PR --> TYPE_UPDATE
    PR --> TYPE_REMOVE
    PR --> TYPE_CATEGORY
    PR --> TYPE_CONFIG
    PR --> TYPE_DOCS
    PR --> TYPE_OTHER
    
    TYPE_ADD --> CHECK_CONTRIB
    TYPE_UPDATE --> CHECK_CONTRIB
    TYPE_REMOVE --> CHECK_CONTRIB
    
    CHECK_CONTRIB --> CHECK_README
    CHECK_README --> CHECK_YAML
    
    CHECK_YAML --> GH_ACTIONS
    GH_ACTIONS --> FILE_CHECK
    
    FILE_CHECK --> APPROVED
    FILE_CHECK --> CHANGES_REQ
```

**PR Validation Flow**: The template enforces change type declaration and checklist completion. Contributors must verify they've read the contributing guidelines and only modified `projects.yaml`. Automated checks detect prohibited README.md modifications.

### Required Checklist Items

1. **Documentation Review**: Confirm reading [CONTRIBUTING.md:1-119]()
2. **File Modification Scope**: Verify only [projects.yaml]() was modified, not [README.md]()

The checklist uses markdown checkbox syntax (`- [ ]` unchecked, `- [x]` checked). All boxes must be checked before approval.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

---

## Category Management

Projects are organized into 34 predefined categories (see [Categories and Taxonomy](#1.3)). If a project doesn't fit existing categories, contributors have two options:

1. **Default to Others**: Omit the `category` property, automatically placing the project in the `Others` category
2. **Suggest New Category**: Open an issue using the "Add or Update Category" template from the [issue page](https://github.com/ml-tooling/best-of-ml-python/issues/new/choose)

New category proposals should include:
- Category name and identifier
- Description of projects that would fit
- Rationale for separate categorization

Sources: [CONTRIBUTING.md:36]()

---

## Community Standards

### Code of Conduct

All contributors must abide by the [Contributor Covenant, version 2.0](./.github/CODE_OF_CONDUCT.md). Key principles include:

**Positive Behaviors**:
- Using welcoming and inclusive language
- Respecting differing viewpoints
- Accepting constructive criticism gracefully
- Focusing on community benefit
- Showing empathy to other members

**Prohibited Behaviors**:
- Sexualized language or unwelcome advances
- Trolling, insults, or personal attacks
- Public or private harassment
- Publishing private information without consent
- Other unprofessional conduct

**Enforcement**: Violations should be reported to `team@mltooling.org`. The project maintainers review complaints confidentially and take appropriate action.

Sources: [.github/CODE_OF_CONDUCT.md:1-76](), [CONTRIBUTING.md:116-118]()

### Project Maintainer Responsibilities

Maintainers are responsible for:
- Clarifying acceptable behavior standards
- Taking corrective action for violations
- Removing, editing, or rejecting contributions not aligned with the Code of Conduct
- Banning contributors for inappropriate behavior

Sources: [.github/CODE_OF_CONDUCT.md:34-44]()

---

## Advanced Contributions

### Improving Metadata Collection

Contributions to the metric collection logic are not made in this repository. The [best-of-generator](https://github.com/best-of-lists/best-of-generator) is a separate external tool that handles:

- API integration with GitHub, PyPI, Conda, Docker Hub, npm, Maven
- Metric aggregation and normalization
- Quality score calculation
- Trending detection

To contribute to metadata collection, submit issues or pull requests to the [best-of-generator repository](https://github.com/best-of-lists/best-of-generator).

Sources: [CONTRIBUTING.md:104-106]()

### Improving Markdown Generation

Similarly, the markdown generation logic resides in [best-of-generator](https://github.com/best-of-lists/best-of-generator). This includes:

- Template processing
- Badge generation
- Project list formatting
- Change report compilation

For template customization specific to this list, modify [config/header.md]() or [config/footer.md](). For generation engine improvements, contribute to the [best-of-generator repository](https://github.com/best-of-lists/best-of-generator).

Sources: [CONTRIBUTING.md:108-110]()

### Creating Your Own Best-of List

The best-of framework is designed for reuse. To create a domain-specific best-of list:

1. Follow the [creation guide](https://github.com/best-of-lists/best-of/blob/main/create-best-of-list.md)
2. Setup takes approximately 3 minutes
3. Includes GitHub Action for automated updates
4. Provides template files for customization

The guide configures the best-of-generator to run automatically via GitHub Actions, requiring minimal ongoing maintenance.

Sources: [CONTRIBUTING.md:112-114]()

---

## Contribution Workflow Sequence

The following diagram shows the complete lifecycle from contributor submission to README publication.

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub as "GitHub<br/>(UI or Git)"
    participant YAML as "projects.yaml"
    participant PR as "Pull Request"
    participant Template as ".github/PULL_REQUEST_TEMPLATE.md"
    participant Maintainer
    participant Main as "main branch"
    participant Workflow as "GitHub Actions<br/>update-best-of-list.yml"
    participant Generator as "best-of-generator"
    participant README as "README.md"
    
    rect rgb(245, 245, 245)
        Note over Contributor,GitHub: Contribution Phase
        Contributor->>GitHub: Fork repository
        Contributor->>YAML: Edit projects.yaml<br/>Add/update project entry
        Contributor->>PR: Create pull request
        PR->>Template: Load PR template
        Template->>Contributor: Display checklist
        Contributor->>Template: Complete checklist<br/>- Read CONTRIBUTING.md<br/>- Not modified README.md
    end
    
    rect rgb(250, 250, 250)
        Note over PR,Maintainer: Review Phase
        PR->>Maintainer: Request review
        Maintainer->>YAML: Verify YAML syntax
        Maintainer->>YAML: Validate project properties
        Maintainer->>YAML: Check uniqueness
        alt Approved
            Maintainer->>Main: Merge PR
        else Changes Requested
            Maintainer->>Contributor: Request modifications
            Contributor->>YAML: Apply changes
        end
    end
    
    rect rgb(255, 255, 255)
        Note over Main,README: Automated Update Phase
        Note over Workflow: Next Thursday 2PM UTC
        Workflow->>Workflow: Trigger scheduled run
        Workflow->>Main: Checkout latest
        Workflow->>Generator: Execute best-of-generator
        Generator->>YAML: Read all project entries
        Generator->>Generator: Collect metrics from APIs
        Generator->>Generator: Calculate quality scores
        Generator->>Generator: Detect trends
        Generator->>README: Generate README.md
        Generator->>Main: Commit generated files
    end
    
    Main->>Contributor: Notify via GitHub
    Contributor->>README: View contribution in list
```

**End-to-End Flow**: Contributors modify `projects.yaml` and submit pull requests using the standardized template. Maintainers validate YAML syntax and project uniqueness before merging. The next scheduled weekly update (Thursdays 2PM UTC) processes the new entry, collecting metrics and regenerating README.md with the contribution visible.

Sources: [CONTRIBUTING.md:1-119](), [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

---

## File Reference Summary

| File Path | Purpose | Contributor Action |
|-----------|---------|-------------------|
| [projects.yaml]() | Single source of truth for all project definitions | ✏️ Edit to add/update projects |
| [CONTRIBUTING.md]() | Complete contribution guidelines | 📖 Read before contributing |
| [README.md]() | Generated project list (auto-updated weekly) | 🚫 Never edit directly |
| [.github/PULL_REQUEST_TEMPLATE.md]() | PR validation checklist | ✅ Complete when submitting PR |
| [.github/CODE_OF_CONDUCT.md]() | Community behavior standards | 📖 Follow always |
| [config/header.md]() | README header template | ✏️ Edit for list introduction changes |
| [config/footer.md]() | README footer template | ✏️ Edit for list footer changes |

Sources: [CONTRIBUTING.md:1-119](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [.github/CODE_OF_CONDUCT.md:1-76]()

---

