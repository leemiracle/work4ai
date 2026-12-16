<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-model-based-RL · page 5 Contributing · fetched 2026-12-07 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document explains how community members can contribute to the awesome-model-based-RL repository through the standardized GitHub fork-and-pull workflow. It covers the technical processes for submitting paper additions, taxonomy updates, and other improvements to maintain the repository's role as a comprehensive MBRL knowledge hub.

For information about the paper collection format and organization system, see [Paper Collection System](#3). For details about the MBRL taxonomy structure, see [MBRL Taxonomy](#2).

## Contribution Architecture

The contribution system operates as a community-driven update mechanism that maintains the repository's currency with the rapidly evolving MBRL research field. The system processes contributions through a standardized Git workflow that ensures quality control while enabling distributed collaboration.

```mermaid
graph TB
    subgraph "Community Contributors"
        RESEARCHERS["Researchers"]
        STUDENTS["Students"] 
        PRACTITIONERS["Practitioners"]
    end
    
    subgraph "Contribution Workflow"
        FORK["Fork Repository"]
        CLONE["git clone"]
        CHANGES["Make Changes"]
        COMMIT["git commit"]
        PUSH["git push"]
        PR["Pull Request"]
    end
    
    subgraph "Repository Maintenance"
        REVIEW["Code Review"]
        MERGE["git merge"]
        UPDATE["README.md Update"]
        NOTIFY["Email Notification"]
    end
    
    subgraph "Content Areas"
        PAPERS["Papers Section"]
        TAXONOMY["MBRL Taxonomy"]
        TUTORIALS["Tutorial Links"]
        CODEBASES["Codebase Links"]
    end
    
    RESEARCHERS --> FORK
    STUDENTS --> FORK
    PRACTITIONERS --> FORK
    
    FORK --> CLONE
    CLONE --> CHANGES
    CHANGES --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> REVIEW
    REVIEW --> MERGE
    MERGE --> UPDATE
    UPDATE --> NOTIFY
    
    CHANGES --> PAPERS
    CHANGES --> TAXONOMY
    CHANGES --> TUTORIALS
    CHANGES --> CODEBASES
```

**Contribution System Architecture**

Sources: [README.md:1458-1461](), [CONTRIBUTING.md:1-49]()

## Git Workflow Implementation

The repository implements a standard fork-and-pull Git workflow that enables distributed contributions while maintaining repository integrity. The process follows established GitHub collaboration patterns with specific formatting requirements.

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant F as "Personal Fork"
    participant L as "Local Repository"
    participant M as "Main Repository"
    
    C->>F: "1. Fork Repository"
    note over F: "github.com/<username>/awesome-model-based-RL"
    
    C->>L: "2. git clone"
    note over L: "Local development environment"
    
    C->>L: "3. Make changes to README.md"
    note over L: "Add papers, update taxonomy, etc."
    
    C->>L: "4. git add <files>"
    C->>L: "5. git commit -m 'add(name): message'"
    note over L: "Standardized commit format"
    
    L->>F: "6. git push origin <branch>"
    
    F->>M: "7. Create Pull Request"
    note over M: "Review and merge process"
    
    M->>C: "8. Email notification on merge"
```

**Fork-and-Pull Git Workflow Sequence**

The workflow begins with forking the main repository to create a personal copy, followed by cloning to establish a local development environment. Contributors make changes locally, commit with standardized messages, push to their fork, and submit pull requests for review.

Sources: [CONTRIBUTING.md:12-48]()

## Commit Message Standards

The repository enforces standardized commit message formats to maintain consistency and enable automated processing. The commit message template follows a structured pattern that identifies the contributor and change type.

### Format Specification

```
<type>(<contributor>): <description>
```

Where:
- `<type>`: Action type (`add`, `feature`, `polish`)
- `<contributor>`: Contributor name or project identifier
- `<description>`: Brief description of changes

### Examples

```bash
git commit -m "add(jrn): add one paper about VE on #neurips2021"
git commit -m "feature(alice): update MBRL taxonomy structure"
git commit -m "polish(bob): fix formatting in ICLR 2024 section"
```

Sources: [CONTRIBUTING.md:29-35]()

## File Modification Targets

Contributors primarily modify specific files within the repository structure to add content and maintain organization. The main target files follow established patterns for different types of contributions.

```mermaid
graph LR
    subgraph "Primary Files"
        README["README.md"]
        CONTRIB["CONTRIBUTING.md"]
    end
    
    subgraph "Content Areas in README.md"
        PAPERS["Papers Sections"]
        TAXONOMY["MBRL Taxonomy"]
        TUTORIALS["Tutorial Links"]
        CODEBASES["Codebase Links"]
        UPDATES["Update Log"]
    end
    
    subgraph "Contribution Types"
        PAPER_ADD["Add New Papers"]
        CONF_UPDATE["Update Conference Lists"]
        TUTORIAL_ADD["Add Tutorial Resources"]  
        CODE_ADD["Add Code Repositories"]
        TAX_UPDATE["Update Taxonomy"]
    end
    
    README --> PAPERS
    README --> TAXONOMY
    README --> TUTORIALS
    README --> CODEBASES
    README --> UPDATES
    
    PAPER_ADD --> PAPERS
    CONF_UPDATE --> PAPERS
    TUTORIAL_ADD --> TUTORIALS
    CODE_ADD --> CODEBASES
    TAX_UPDATE --> TAXONOMY
```

**File Modification Architecture**

Most contributions target `README.md` which serves as the central content hub. The file contains structured sections for different content types, each following specific formatting requirements.

Sources: [CONTRIBUTING.md:5-7](), [README.md:35-61]()

## Paper Entry Format Requirements

New paper contributions must follow the standardized entry format to maintain consistency across the repository. The format includes specific fields and markdown structure requirements.

### Required Format

```markdown
- [Paper Title](paper_link) [additional_links]
  - Author1, Author2, Author3
  - Key: key problems and insights description
  - OpenReview: optional review scores
  - ExpEnv: experiment environments
```

### Format Implementation Example

```markdown
- [Dream to Control: Learning Behaviors by Latent Imagination](https://arxiv.org/abs/1912.01603)
  - Danijar Hafner, Timothy Lillicrap, Jimmy Ba, Mohammad Norouzi
  - Key: DreamerV1, latent space imagination
  - ExpEnv: [deepmind control suite](https://github.com/deepmind/dm_control), [atari](https://github.com/openai/gym)
```

The format ensures that each paper entry contains sufficient metadata for researchers to quickly assess relevance and access resources.

Sources: [README.md:95-102](), [README.md:165-168]()

## Pull Request Process

The pull request process provides quality control and integration mechanisms for community contributions. The process includes review stages and automated notifications to maintain contributor engagement.

### Process Steps

1. **Submission**: Contributors submit pull requests through GitHub interface
2. **Review**: Repository maintainers review changes for format compliance and content accuracy
3. **Discussion**: Issues or improvements discussed through GitHub comments
4. **Integration**: Approved changes merged into main branch
5. **Notification**: Contributors receive email notifications upon successful merge

### GitHub Interface Integration

The process utilizes standard GitHub features including the `Contribute` button interface and pull request creation workflow. Contributors access these through the web interface after pushing changes to their forks.

Sources: [CONTRIBUTING.md:43-47]()

## Content Categories and Standards

The repository organizes contributions into distinct content categories, each with specific standards and formatting requirements. This structure enables efficient navigation and maintenance.

| Category | Location | Format Requirements | Update Frequency |
|----------|----------|---------------------|------------------|
| **Classic Papers** | `README.md:104-180` | Standard paper format | Occasional |
| **Conference Papers** | `README.md:182-1402` | Conference-grouped sections | After each major conference |
| **MBRL Taxonomy** | `README.md:63-91` | Algorithm categorization | When new paradigms emerge |
| **Tutorials** | `README.md:1446-1450` | Link and description format | As new resources become available |
| **Codebases** | `README.md:1452-1456` | Repository links with descriptions | When significant libraries emerge |

The categorization system enables systematic organization of MBRL knowledge while providing clear guidelines for contributors.

Sources: [README.md:35-61](), [README.md:95-102]()

## Repository Integration Flow

Contributions integrate into the broader repository ecosystem through automated and manual processes that maintain the system's role as a comprehensive MBRL knowledge hub.

```mermaid
graph TB
    subgraph "Contribution Input"
        NEW_PAPERS["New Paper Additions"]
        CONF_UPDATES["Conference Updates"] 
        RESOURCE_ADDS["Resource Additions"]
    end
    
    subgraph "Integration Process"
        FORMAT_CHECK["Format Validation"]
        CONTENT_REVIEW["Content Review"]
        CATEGORY_ASSIGN["Category Assignment"]
        INDEX_UPDATE["Index Updates"]
    end
    
    subgraph "Repository State"
        MAIN_README["README.md"]
        UPDATE_LOG["Update Timeline"]
        TAXONOMY_VIS["assets/mbrl-taxonomy.png"]
    end
    
    subgraph "Community Access"
        RESEARCHER_ACCESS["Research Community Access"]
        CITATION_USE["Citation and Reference Use"]
        EDUCATIONAL_USE["Educational Applications"]
    end
    
    NEW_PAPERS --> FORMAT_CHECK
    CONF_UPDATES --> FORMAT_CHECK  
    RESOURCE_ADDS --> FORMAT_CHECK
    
    FORMAT_CHECK --> CONTENT_REVIEW
    CONTENT_REVIEW --> CATEGORY_ASSIGN
    CATEGORY_ASSIGN --> INDEX_UPDATE
    
    INDEX_UPDATE --> MAIN_README
    INDEX_UPDATE --> UPDATE_LOG
    CONTENT_REVIEW --> TAXONOMY_VIS
    
    MAIN_README --> RESEARCHER_ACCESS
    MAIN_README --> CITATION_USE
    MAIN_README --> EDUCATIONAL_USE
```

**Repository Integration and Access Flow**

The integration process ensures that contributions enhance the repository's value as a research resource while maintaining quality and accessibility standards.

Sources: [README.md:1-32](), [README.md:1458-1461]()

---

