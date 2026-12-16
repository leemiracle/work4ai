<!-- source: DeepWiki mcp.deepwiki.com · repo sindresorhus/awesome · page 2 Contributing to Awesome · fetched 2026-11-19 -->

# Contributing to Awesome

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)
- [create-list.md](create-list.md)
- [pull_request_template.md](pull_request_template.md)

</details>



This document provides a comprehensive overview of contributing to the awesome ecosystem, covering the different types of contributions and general workflow processes. The awesome repository operates as a curated meta-directory that maintains quality through community-driven processes and automated validation.

For specific step-by-step instructions on adding items to existing lists, see [Adding to Existing Lists](#2.1). For creating entirely new awesome lists, see [Creating a New List](#2.2). For detailed pull request requirements and validation checklists, see [Pull Request Requirements](#2.3).

## Types of Contributions

The awesome ecosystem supports three primary contribution types, each with distinct workflows and requirements:

| Contribution Type | Target | Process Complexity | Review Requirements |
|------------------|--------|-------------------|-------------------|
| Adding to existing lists | External awesome repositories | Low | External maintainer review |
| Adding new lists | This repository (`sindresorhus/awesome`) | High | Template compliance + peer review |
| Creating new lists | New repository creation | High | 30-day maturation + full validation |

### Contributing to External Lists

Most contribution activity occurs in external awesome repositories. Contributors add items directly to the target list's `readme.md` file following that repository's specific guidelines and maintainer preferences.

### Contributing to the Meta-Directory

Adding new awesome lists to the central directory requires adherence to strict quality standards defined in [pull_request_template.md:1-50]() and validation through the automated workflow system.

### Creating New Awesome Lists

New list creation involves establishing a new repository, allowing 30-day maturation, and meeting all quality criteria before submission to the meta-directory.

Sources: [contributing.md:5-31]()

## Contribution Workflow Overview

```mermaid
flowchart TD
    START["Contributor Intent"]
    
    subgraph "Contribution Path Decision"
        TYPE_CHECK{"Contribution Type?"}
        EXISTING["Add to Existing List"]
        NEW_ENTRY["Add New List to Directory"]
        CREATE_LIST["Create New Awesome List"]
    end
    
    subgraph "External Repository Process"
        EXT_README["Edit External readme.md"]
        EXT_PR["Submit External PR"]
        EXT_REVIEW["External Maintainer Review"]
    end
    
    subgraph "Meta-Directory Process"
        PREREQ["Check Prerequisites"]
        TEMPLATE["Follow pull_request_template.md"]
        PEER_REV["Complete 2 PR Reviews"]
        META_PR["Submit PR to sindresorhus/awesome"]
        AUTO_VALIDATE["GitHub Actions Validation"]
        MANUAL_REVIEW["Maintainer Review"]
    end
    
    subgraph "New List Creation Process"
        SETUP_REPO["Create Repository"]
        WAIT_30["Wait 30 Days"]
        BUILD_CONTENT["Develop List Content"]
        MEET_STANDARDS["Meet Quality Standards"]
        SUBMIT_META["Submit to Meta-Directory"]
    end
    
    START --> TYPE_CHECK
    TYPE_CHECK -->|"Existing Item"| EXISTING
    TYPE_CHECK -->|"New List Entry"| NEW_ENTRY
    TYPE_CHECK -->|"Brand New List"| CREATE_LIST
    
    EXISTING --> EXT_README
    EXT_README --> EXT_PR
    EXT_PR --> EXT_REVIEW
    
    NEW_ENTRY --> PREREQ
    PREREQ --> TEMPLATE
    TEMPLATE --> PEER_REV
    PEER_REV --> META_PR
    META_PR --> AUTO_VALIDATE
    AUTO_VALIDATE --> MANUAL_REVIEW
    
    CREATE_LIST --> SETUP_REPO
    SETUP_REPO --> WAIT_30
    WAIT_30 --> BUILD_CONTENT
    BUILD_CONTENT --> MEET_STANDARDS
    MEET_STANDARDS --> SUBMIT_META
    SUBMIT_META --> PREREQ
```

Sources: [contributing.md:5-31]()

## Prerequisites and Requirements

### GitHub Account Requirement

All contributions require a GitHub account as specified in [contributing.md:17](). The platform provides the collaborative infrastructure for pull requests, code review, and automated validation.

### Code of Conduct Compliance

Contributors must abide by the terms defined in [code-of-conduct.md]() as referenced in [contributing.md:3](). This establishes behavioral standards and community expectations across the entire awesome ecosystem.

### Technical Prerequisites

Contributors need familiarity with:
- GitHub Flavored Markdown syntax
- Git workflow and pull request process
- Basic understanding of awesome list formatting conventions

Sources: [contributing.md:3](), [contributing.md:17](), [contributing.md:22]()

## Quality Standards Framework

```mermaid
graph TB
    subgraph "Documentation Standards"
        CONTRIB["contributing.md"]
        TEMPLATE["pull_request_template.md"]
        CREATE["create-list.md"]
        COC["code-of-conduct.md"]
    end
    
    subgraph "Validation Processes"
        PEER["2 PR Reviews Required"]
        AUTO["Automated GitHub Actions"]
        LINT["awesome-lint Validation"]
        MANUAL["Maintainer Review"]
    end
    
    subgraph "Quality Gates"
        AGE["30-Day Maturation"]
        STANDARDS["Awesome Manifesto Compliance"]
        FORMAT["Formatting Requirements"]
        UNICORN["Unicorn Verification"]
    end
    
    subgraph "File Targets"
        README["readme.md"]
        TARGET_REPO["External Repository"]
    end
    
    CONTRIB --> PEER
    TEMPLATE --> AUTO
    CREATE --> AGE
    COC --> MANUAL
    
    PEER --> STANDARDS
    AUTO --> LINT
    AGE --> STANDARDS
    
    STANDARDS --> FORMAT
    FORMAT --> UNICORN
    LINT --> MANUAL
    UNICORN --> MANUAL
    
    MANUAL --> README
    PEER --> TARGET_REPO
```

Sources: [contributing.md:7](), [contributing.md:11](), [contributing.md:28]()

## Pull Request Update Process

When maintainers request changes to pull requests, contributors can modify their submissions through several methods as outlined in [contributing.md:30](). Common reasons for revision requests include:

- Spelling errors or formatting issues
- Non-compliance with awesome list guidelines
- Missing required template elements
- Insufficient peer review completion

The update process maintains the original pull request while allowing iterative improvements based on maintainer feedback.

Sources: [contributing.md:26-31]()

## Integration with Automated Systems

The contribution system integrates with automated validation through GitHub Actions workflows that execute quality checks on submitted pull requests. This automation supplements manual review processes while maintaining the community-driven nature of awesome list curation.

For detailed information about automated validation processes, see [Automated Validation](#3.3). For comprehensive quality standards, see [Content Quality Standards](#3.2).

Sources: [contributing.md:7]()

---

