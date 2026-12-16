<!-- source: DeepWiki mcp.deepwiki.com · repo cbovis/awesome-digital-nomads · page 2 Contributing to the Repository · fetched 2026-11-17 -->

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-of-conduct.md](code-of-conduct.md)
- [contributing.md](contributing.md)

</details>



This document provides a comprehensive guide for contributing to the Awesome Digital Nomads repository. It covers the governance framework, behavioral standards, technical requirements, and quality assurance processes that ensure contributions maintain the repository's high standards as a curated resource collection for digital nomads.

For detailed information about the specific resource categories and content structure, see [Awesome Digital Nomads Overview](#1). For technical development environment setup, see [Development Configuration](#3).

## Contribution Governance System

The repository implements a structured governance system that ensures quality control and community standards for all contributions. The system operates through two primary governance documents that work together to maintain repository integrity.

### Governance Workflow

```mermaid
graph TD
    A["External Contributor"] --> B["Read code-of-conduct.md"]
    B --> C["Read contributing.md"]
    C --> D["Follow Formatting Guidelines"]
    D --> E["Submit Pull Request"]
    E --> F["Maintainer Review"]
    F --> G{"Meets Standards?"}
    G -->|"Yes"| H["Merge to README.md"]
    G -->|"No"| I["Request Changes"]
    I --> J["Contributor Updates PR"]
    J --> F
    
    K[".editorconfig"] --> D
    L[".gitattributes"] --> D
    
    H --> M["Enhanced Digital Nomad Resources"]
    
    style H fill:#e1f5fe
    style M fill:#e8f5e8
```

Sources: [contributing.md:1-27](), [code-of-conduct.md:1-75]()

### Governance File Structure

The contribution system is built on two core governance files that define behavioral and technical standards:

| File | Purpose | Key Sections |
|------|---------|--------------|
| `code-of-conduct.md` | Behavioral standards and community guidelines | Pledge, Standards, Responsibilities, Enforcement |
| `contributing.md` | Technical contribution guidelines and formatting rules | PR Guidelines, Format Requirements, Update Process |

Sources: [code-of-conduct.md:1-75](), [contributing.md:1-27]()

## Behavioral Standards Framework

The repository operates under the Contributor Covenant Code of Conduct, which establishes a harassment-free environment for all participants. The code of conduct defines both acceptable and unacceptable behaviors.

### Community Standards

The behavioral framework includes specific standards outlined in [code-of-conduct.md:13-32]():

**Positive Behaviors:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences  
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Prohibited Behaviors:**
- Sexualized language or imagery and unwelcome sexual attention
- Trolling, insulting/derogatory comments, and personal or political attacks
- Public or private harassment
- Publishing others' private information without explicit permission
- Other conduct inappropriate in a professional setting

### Enforcement Mechanism

```mermaid
graph LR
    A["Unacceptable Behavior"] --> B["Report to sindresorhus@gmail.com"]
    B --> C["Project Team Review"]
    C --> D["Investigation Process"]
    D --> E["Appropriate Response"]
    E --> F["Confidentiality Maintained"]
    
    G["Project Maintainers"] --> H["Remove/Edit/Reject Content"]
    G --> I["Temporary/Permanent Bans"]
```

The enforcement system includes maintainer responsibilities defined in [code-of-conduct.md:36-44](), where project maintainers have the authority to remove, edit, or reject contributions that violate the code of conduct.

Sources: [code-of-conduct.md:13-32](), [code-of-conduct.md:36-44](), [code-of-conduct.md:57-62]()

## Technical Contribution Requirements

The repository maintains strict formatting and submission standards to ensure consistency across all resource entries. These requirements are specified in the contributing guidelines.

### Pull Request Format

Contributors must follow the specific format outlined in [contributing.md:14]():

```
[name](link) - Description.
```

### Submission Guidelines

The technical requirements include several mandatory standards from [contributing.md:7-21]():

| Requirement | Description |
|-------------|-------------|
| **Useful Title** | PR should include link and justification for inclusion |
| **Duplicate Check** | Search previous suggestions before submitting |
| **Maturity Period** | Wait at least 2 weeks before submitting newly created resources |
| **Personal Experience** | Must have read or used the submitted resource |
| **Individual PRs** | Make separate pull requests for each suggestion |
| **Description Format** | Short, simple, descriptive with proper capitalization and punctuation |
| **Quality Assurance** | Check spelling, grammar, and remove trailing whitespace |
| **Categorization** | Add to bottom of relevant section; new categories welcome |

### Formatting Standards

```mermaid
graph TD
    A["Resource Submission"] --> B["Format Check: [name](link) - Description."]
    B --> C["Description Validation"]
    C --> D["Capital letter start?"]
    D --> E["Full stop end?"]
    E --> F["Spelling/Grammar Check"]
    F --> G["Whitespace Removal"]
    G --> H["Category Placement"]
    H --> I["Bottom of relevant section"]
    
    style B fill:#fff3e0
    style I fill:#e8f5e8
```

Sources: [contributing.md:7-21](), [contributing.md:14]()

## Review and Quality Assurance Process

The repository implements a comprehensive review system to maintain the quality and relevance of all contributed resources. This process ensures that only valuable, well-formatted content is added to the main resource collection.

### Review Workflow

The review process follows a structured approach defined in [contributing.md:24-26]():

```mermaid
graph TD
    A["Pull Request Submitted"] --> B["Maintainer Review"]
    B --> C{"Standards Check"}
    C -->|"Meets All Requirements"| D["Merge PR"]
    C -->|"Needs Changes"| E["Request Modifications"]
    E --> F["Contributor Updates Existing PR"]
    F --> B
    
    G["No New PR Required"] --> F
    H["Update Guide Available"] --> F
    
    style D fill:#e8f5e8
    style E fill:#fff3e0
```

### Quality Control Checkpoints

The review system evaluates contributions against multiple criteria:

1. **Content Quality**: Resource must be valuable to digital nomads
2. **Format Compliance**: Must follow the specified `[name](link) - Description.` format
3. **Uniqueness**: No duplicate submissions
4. **Maturity**: Resources should be established (2+ weeks old)
5. **Experience**: Contributor must have used the resource
6. **Technical Standards**: Proper grammar, spelling, and formatting

### Content Integration Process

```mermaid
graph LR
    A["Approved Contribution"] --> B["README.md Update"]
    B --> C["Relevant Section Addition"]
    C --> D["Bottom Placement"]
    D --> E["Enhanced Resource Collection"]
    
    F["New Category Suggestion"] --> G["Categorization Review"]
    G --> H["Category Creation/Modification"]
    H --> B
    
    style E fill:#e1f5fe
```

Sources: [contributing.md:24-26](), [contributing.md:19-20]()

## Repository Structure and Contribution Targets

The contribution system primarily targets the main resource file, with all governance and quality control mechanisms designed to maintain the integrity of the central resource collection.

### File System Architecture

```mermaid
graph TB
    subgraph "Contribution Targets"
        README["README.md (Primary Target)"]
        README --> CAT1["Travel Planning Resources"]
        README --> CAT2["Insurance Providers"]
        README --> CAT3["Flight Tools"]
        README --> CAT4["Accommodation Platforms"]
        README --> CAT5["Remote Work Resources"]
        README --> CAT6["Community Platforms"]
    end
    
    subgraph "Governance System"
        COC["code-of-conduct.md"]
        CONTRIB["contributing.md"]
    end
    
    subgraph "Development Config"
        EDITOR[".editorconfig"]
        GITATTR[".gitattributes"]
    end
    
    COC --> README
    CONTRIB --> README
    EDITOR --> README
    GITATTR --> README
    
    style README fill:#e1f5fe
```

The contribution system is designed around the central importance of `README.md`, which contains the primary value of the repository as a curated resource collection. All governance and technical configuration files support the quality and consistency of contributions to this central file.

### Importance Distribution

The repository's structure reflects the critical importance of the main content file relative to supporting governance and configuration files:

- `README.md`: Primary contribution target (35.34 importance score)
- `code-of-conduct.md`: Behavioral governance (1.04 importance score)  
- `contributing.md`: Technical guidelines (1.04 importance score)
- Development configuration files: Technical support (1.05 importance score each)

This distribution confirms that the repository's primary value lies in its curated content, with all other files serving essential but supporting roles in maintaining contribution quality.

Sources: [README.md](), [code-of-conduct.md:1-75](), [contributing.md:1-27]()

---

