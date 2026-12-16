<!-- source: DeepWiki mcp.deepwiki.com · repo lukasz-madon/awesome-remote-job · page 3 Contribution System · fetched 2026-11-17 -->

# Contribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

The Contribution System manages community-driven resource submissions to the Awesome Remote Job curated list. This system implements quality gates, standardized workflows, and automated validation to maintain the integrity of 500+ external resource links while enabling distributed content curation.

For details about the specific submission requirements and quality criteria, see [Submission Guidelines](#3.1). For the technical implementation of pull request processing, see [Pull Request Workflow](#3.2). For automated quality assurance mechanisms, see [Quality Assurance & Automation](#4).

## Contribution Workflow Overview

The contribution system operates as a multi-stage pipeline that processes community submissions through standardized quality gates before integration into the main resource list.

### High-Level Contribution Pipeline

```mermaid
flowchart TD
    Contributor["Contributor"] --> PR_Create["Create Pull Request"]
    PR_Create --> PR_Template[".github/PULL_REQUEST_TEMPLATE.md"]
    PR_Template --> Guidelines_Check["CONTRIBUTING.md Validation"]
    Guidelines_Check --> Quality_Gates["Quality Gate Processing"]
    
    Quality_Gates --> Job_Board_Gate["Job Board Quality Gate"]
    Quality_Gates --> Content_Gate["Content Validation Gate"]
    Quality_Gates --> Format_Gate["Format Compliance Gate"]
    Quality_Gates --> DNA_Gate["Remote DNA Gate"]
    
    Job_Board_Gate --> Review_Process["Maintainer Review"]
    Content_Gate --> Review_Process
    Format_Gate --> Review_Process
    DNA_Gate --> Review_Process
    
    Review_Process --> Approved{"Approved?"}
    Approved -->|Yes| Merge["Merge to README.md"]
    Approved -->|No| Reject["Reject with Feedback"]
    
    Merge --> Link_Validation["awesome_bot Validation"]
    Link_Validation --> Live_List["Live Resource List"]
```

**Multi-Gate Validation System**

The system implements four primary quality gates that submissions must pass:

| Gate Type | Validation Criteria | File Reference |
|-----------|-------------------|----------------|
| Job Board Quality | High quality, no paywalls, unique value proposition | [CONTRIBUTING.md:7]() |
| Content Validation | Meaningful content, 6+ months of activity | [CONTRIBUTING.md:23]() |
| Format Compliance | Alphabetical sorting, character limits, description format | [CONTRIBUTING.md:11,18]() |
| Remote DNA | Dedicated remote-first companies, not just remote-friendly | [CONTRIBUTING.md:24]() |

Sources: [CONTRIBUTING.md:1-31](), [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

## Quality Gate Implementation

### Submission Format Validation

The system enforces strict formatting requirements to maintain list consistency and searchability.

```mermaid
flowchart LR
    Submission["Resource Submission"] --> Format_Check["Format Validation"]
    Format_Check --> Name_Length["Name + Description < 100 chars"]
    Format_Check --> Link_Format["[Name](link) - Description format"]
    Format_Check --> Alphabetical["Alphabetical Sorting"]
    Format_Check --> Objective_Language["Objective Language Check"]
    
    Name_Length --> Pass{"All Checks Pass?"}
    Link_Format --> Pass
    Alphabetical --> Pass
    Objective_Language --> Pass
    
    Pass -->|Yes| Approved_Format["Format Approved"]
    Pass -->|No| Format_Rejection["Format Rejection"]
```

**Format Requirements Implementation:**

- **Character Limit Enforcement**: `Name + Description < 100 characters` [CONTRIBUTING.md:18]()
- **Link Structure**: `[Name](link) - Description.` format [CONTRIBUTING.md:18]()
- **Alphabetical Ordering**: Resources must maintain alphabetical sort [CONTRIBUTING.md:11]()
- **Objective Language**: No marketing language, optimize for "greppability" [CONTRIBUTING.md:19-22]()

### Content Quality Gates

```mermaid
flowchart TD
    Content_Submission["Content Submission"] --> Uniqueness_Check["Duplicate Check"]
    Uniqueness_Check --> Link_Validation["Link Functionality Check"]
    Link_Validation --> Content_Maturity["Content Maturity Check"]
    Content_Maturity --> Category_Fit["Category Appropriateness"]
    
    Category_Fit --> Special_Gates["Special Category Gates"]
    Special_Gates --> Job_Board_Special["Job Board: Paywall + Uniqueness"]
    Special_Gates --> Company_Special["Company: Remote DNA"]
    Special_Gates --> General_Special["General: Career Page Links"]
    
    Job_Board_Special --> Final_Validation["Final Content Validation"]
    Company_Special --> Final_Validation
    General_Special --> Final_Validation
```

**Special Category Requirements:**

- **Job Boards**: Must be significantly different from existing boards, no paywalls [CONTRIBUTING.md:7]()
- **Companies**: Must have "remote DNA" - dedicated to remote work as core business model [CONTRIBUTING.md:24]()
- **Career Links**: Link to career/job pages, not individual job posts [CONTRIBUTING.md:25]()
- **No Agencies**: Recruitment agencies are explicitly excluded [CONTRIBUTING.md:26]()

Sources: [CONTRIBUTING.md:7-26]()

## Pull Request Template System

The `.github/PULL_REQUEST_TEMPLATE.md` provides a structured submission interface that guides contributors through the required information.

### Template Structure Analysis

```mermaid
flowchart LR
    PR_Template[".github/PULL_REQUEST_TEMPLATE.md"] --> URL_Section["URL Input Section"]
    PR_Template --> Description_Section["Description Input Section"]
    PR_Template --> Guidelines_Reference["CONTRIBUTING.md Reference"]
    
    URL_Section --> URL_Validation["URL Validation Process"]
    Description_Section --> Content_Validation["Content Quality Check"]
    Guidelines_Reference --> Rule_Compliance["Rule Compliance Check"]
    
    URL_Validation --> Merged_Validation["Combined Validation"]
    Content_Validation --> Merged_Validation
    Rule_Compliance --> Merged_Validation
```

**Template Components:**

1. **URL Input**: Direct URL submission field [.github/PULL_REQUEST_TEMPLATE.md:3-5]()
2. **Value Explanation**: Requires explanation of resource value [.github/PULL_REQUEST_TEMPLATE.md:7-9]()
3. **Guidelines Reference**: Links to full contribution guidelines [.github/PULL_REQUEST_TEMPLATE.md:11]()

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

## Dead Link Management System

The contribution system includes automated dead link detection and management policies to maintain resource list integrity.

### Dead Link Policy Implementation

```mermaid
flowchart TD
    awesome_bot["awesome_bot Validation"] --> Link_Check["Link Status Check"]
    Link_Check --> Dead_Link{"Link Dead?"}
    Dead_Link -->|Yes| Auto_Remove["Automatic Removal"]
    Dead_Link -->|No| Keep_Link["Maintain in List"]
    
    Auto_Remove --> README_Update["README.md Update"]
    README_Update --> Community_Notification["Community Re-addition Welcome"]
    
    Community_Notification --> Re_Addition_PR["Re-addition Pull Request"]
    Re_Addition_PR --> New_Validation["Fresh Link Validation"]
    New_Validation --> Contribution_Process["Standard Contribution Process"]
```

**Dead Link Policy Mechanics:**

- **Validation Tool**: Uses `awesome_bot` for automated link checking [CONTRIBUTING.md:30]()
- **Automatic Removal**: Dead links are automatically removed from the list [CONTRIBUTING.md:30]()
- **Re-addition Process**: Community can submit PRs to re-add working links [CONTRIBUTING.md:30]()
- **Maintainer Efficiency**: Saves maintainer time by automating dead link cleanup [CONTRIBUTING.md:30]()

Sources: [CONTRIBUTING.md:28-31]()

## Individual Contribution Requirements

The system enforces strict per-contribution requirements to maintain review quality and prevent spam.

### Per-Contribution Rules

| Requirement | Implementation | File Reference |
|-------------|----------------|----------------|
| Individual PRs | Each suggestion requires separate pull request | [CONTRIBUTING.md:12]() |
| Commit Message Format | `Add Company Foo.io` (no "awesome" prefix) | [CONTRIBUTING.md:16]() |
| Spelling/Grammar | Manual validation required | [CONTRIBUTING.md:9]() |
| Whitespace Management | Text editor must remove trailing whitespace | [CONTRIBUTING.md:13]() |
| Category Selection | Must choose appropriate section | [CONTRIBUTING.md:10]() |

**Process Enforcement:**
- **Single Resource per PR**: Prevents bulk submissions that are difficult to review [CONTRIBUTING.md:12]()
- **Standardized Commit Messages**: Enables consistent git history [CONTRIBUTING.md:16]()
- **Category Validation**: Ensures proper resource organization [CONTRIBUTING.md:10]()

Sources: [CONTRIBUTING.md:9-16]()

---

