<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · page 3 Contributing to the List · fetched 2026-11-17 -->

# Contributing to the List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/PULL_REQUEST_TEMPLATE.md](.github/workflows/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide for contributing to the Awesome Production Machine Learning curated list. It covers the complete contribution lifecycle, from identifying eligible tools to navigating the review process. Contributors should read this page to understand:

- Quality criteria for tool inclusion
- The dual-path contribution workflow (Pull Requests vs. Issues)
- Review policies and maintainer decision-making processes
- How to propose new category sections

For information about the repository's overall structure and organization, see [Overview](#1). For details on the automated release and distribution systems that publish your contributions, see [Repository Infrastructure](#4).

---

## Contribution Philosophy

The Awesome Production Machine Learning list follows a **curation-first philosophy** rather than attempting to be an exhaustive directory. This approach prioritizes quality, community validation, and active maintenance over comprehensive coverage.

**Core Principles:**

| Principle | Description | Rationale |
|-----------|-------------|-----------|
| Notable, not exhaustive | Focus on widely-adopted, proven tools | Prevents list bloat and maintains quality |
| Community validation required | Minimum GitHub star threshold | Ensures tools have real-world usage |
| Active maintenance only | Updated within last 12 months | Prevents outdated or abandoned tools |
| Single categorization | Each tool appears in exactly one section | Maintains clear organizational structure |
| Alphabetical ordering | Tools sorted A-Z within sections | Enables easy scanning and prevents bias |

**Sources:** [CONTRIBUTING.md:1-12]()

---

## Tool Inclusion Criteria

### Eligibility Requirements

The following table summarizes the mandatory criteria for tool inclusion:

| Criterion | CONTRIBUTING.md Standard | PR Template Standard | Enforcement Location |
|-----------|-------------------------|---------------------|---------------------|
| **GitHub Stars** | Minimum 500 stars | Minimum 1000 stars | [CONTRIBUTING.md:10](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:9]() |
| **Active Maintenance** | Updated within last 12 months | Updated within last 12 months | [CONTRIBUTING.md:11](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:11]() |
| **Archive Status** | Must not be archived | Must not be archived | [CONTRIBUTING.md:11](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:11]() |
| **Section Placement** | Listed in single section only | Listed in single section only | [CONTRIBUTING.md:9](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:10]() |
| **Alphabetical Order** | Required within section | Required within section | [CONTRIBUTING.md:8](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:12]() |

### Star Count Discrepancy

There is a documented discrepancy in the minimum star requirement:

- **CONTRIBUTING.md:** Specifies 500 stars [CONTRIBUTING.md:10]()
- **Pull Request Template:** Specifies 1000 stars [.github/workflows/PULL_REQUEST_TEMPLATE.md:9]()

This represents an **evolution in quality standards**. The higher threshold (1000 stars) in the PR template reflects the current enforcement policy, while CONTRIBUTING.md may represent historical or aspirational guidance. Contributors should target **1000+ stars** to ensure acceptance.

### Maintenance Verification

Tools must demonstrate active development through:

- Recent commits (within 12 months)
- Non-archived repository status on GitHub
- Ongoing issue/PR activity indicating community engagement

**Sources:** [CONTRIBUTING.md:10-11](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:9-11]()

---

## Contribution Workflow Architecture

### Dual-Path Decision Tree

```mermaid
graph TB
    START["Contribution Intent"]
    
    IDENTIFY["Identify what to contribute"]
    
    TOOL_EXISTS{"Does appropriate<br/>category exist?"}
    
    TOOL_PATH["Path A:<br/>Add/Update Tool"]
    SECTION_PATH["Path B:<br/>Propose New Section"]
    
    VERIFY_TOOL["Verify tool meets criteria:<br/>• 1000+ GitHub stars<br/>• Active maintenance<br/>• Not archived<br/>• Alphabetical placement<br/>• Single section only"]
    
    IDENTIFY_TOOLS["Identify minimum 5 tools<br/>for new section"]
    
    CREATE_PR["Create Pull Request<br/>File: PULL_REQUEST_TEMPLATE.md"]
    OPEN_ISSUE["Open GitHub Issue<br/>for discussion"]
    
    CHECKLIST["Complete PR Checklist:<br/>• Stars verification<br/>• Single section<br/>• Active maintenance<br/>• Alphabetical order"]
    
    COMMUNITY_DISCUSS["Community Discussion<br/>on section need"]
    
    REVIEW["Maintainer Review<br/>Process"]
    
    FEEDBACK{"Initial Feedback"}
    
    DECISION{"Decision within<br/>few exchanges?"}
    
    MERGED["PR Merged /<br/>Issue Accepted"]
    CLOSED["PR/Issue Closed<br/>(Limited Discussions)"]
    
    START --> IDENTIFY
    IDENTIFY --> TOOL_EXISTS
    
    TOOL_EXISTS -->|"Yes"| TOOL_PATH
    TOOL_EXISTS -->|"No"| SECTION_PATH
    
    TOOL_PATH --> VERIFY_TOOL
    SECTION_PATH --> IDENTIFY_TOOLS
    
    VERIFY_TOOL --> CREATE_PR
    IDENTIFY_TOOLS --> OPEN_ISSUE
    
    CREATE_PR --> CHECKLIST
    OPEN_ISSUE --> COMMUNITY_DISCUSS
    
    CHECKLIST --> REVIEW
    COMMUNITY_DISCUSS --> REVIEW
    
    REVIEW --> FEEDBACK
    FEEDBACK --> DECISION
    
    DECISION -->|"Yes"| MERGED
    DECISION -->|"No - Extended debate"| CLOSED
```

**Diagram: Contribution Workflow Decision Tree**

This diagram illustrates the two distinct contribution paths:

- **Path A (Tool Addition):** Use when adding a tool to an existing category. Follow the Pull Request workflow with the standardized template.
- **Path B (New Section):** Use when proposing a new category. Requires opening an issue to demonstrate need through identifying 5+ eligible tools.

**Sources:** [CONTRIBUTING.md:1-19](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:1-16]()

---

## Pull Request Process

### PR Template Structure

The Pull Request template is located at [.github/workflows/PULL_REQUEST_TEMPLATE.md:1-16]() and contains two main sections:

#### Description Section

```markdown
## Description

Please provide a brief description of your contribution:
```

This section should include:
- Name of the tool being added/updated
- Category placement
- Justification for inclusion (if not obvious from stars)

#### Checklist Section

```markdown
## Checklist

Please make sure your PR meets the following requirements:

- [ ] The tool should have a minimum of 1000 stars on GitHub.
- [ ] The tool should not be listed in more than one section.
- [ ] The tool should not be archived and must have been actively maintained within the last 12 months.
- [ ] Ensure that all contributions are listed in alphabetical order within their respective sections.
```

### Checklist Verification Workflow

```mermaid
stateDiagram-v2
    [*] --> CreatePR: "Fork and edit README.md"
    
    state CreatePR {
        [*] --> FillDescription
        FillDescription --> CheckItem1
        
        state "Checklist Item 1" as CheckItem1 {
            [*] --> VerifyStars: "Visit tool's GitHub page"
            VerifyStars --> CountStars: "Check star count ≥ 1000"
            CountStars --> MarkCheckbox1: "✓ if >= 1000"
        }
        
        CheckItem1 --> CheckItem2
        
        state "Checklist Item 2" as CheckItem2 {
            [*] --> SearchReadme: "Search README.md for tool name"
            SearchReadme --> VerifyUnique: "Confirm appears in 1 section only"
            VerifyUnique --> MarkCheckbox2: "✓ if unique"
        }
        
        CheckItem2 --> CheckItem3
        
        state "Checklist Item 3" as CheckItem3 {
            [*] --> CheckArchiveStatus: "Verify not archived"
            CheckArchiveStatus --> CheckLastCommit: "Verify commit within 12 months"
            CheckLastCommit --> MarkCheckbox3: "✓ if active"
        }
        
        CheckItem3 --> CheckItem4
        
        state "Checklist Item 4" as CheckItem4 {
            [*] --> SortSection: "Verify alphabetical order"
            SortSection --> InsertCorrectly: "Place tool in alphabetical position"
            InsertCorrectly --> MarkCheckbox4: "✓ if ordered"
        }
        
        CheckItem4 --> SubmitPR
    }
    
    CreatePR --> MaintainerReview
    
    state MaintainerReview {
        [*] --> InitialFeedback: "Maintainer provides feedback"
        InitialFeedback --> EvaluateCriteria: "Check against standards"
        EvaluateCriteria --> Discussion
        
        state Discussion {
            [*] --> ExchangeCount: "Count discussion exchanges"
            ExchangeCount --> LimitCheck: "Few exchanges?"
            LimitCheck --> ContinueOrClose: "Decide"
        }
    }
    
    MaintainerReview --> Decision
    
    state Decision {
        [*] --> MetCriteria: "All checklist items valid?"
        MetCriteria --> ShortDiscussion: "Discussion length acceptable?"
        ShortDiscussion --> FinalDecision
    }
    
    Decision --> Merged: "Accepted"
    Decision --> Closed: "Rejected"
    
    Merged --> [*]
    Closed --> [*]
```

**Diagram: Pull Request Checklist Verification State Machine**

Each checklist item maps to a specific verification step that contributors must perform before submission.

**Sources:** [.github/workflows/PULL_REQUEST_TEMPLATE.md:5-13]()

---

## Proposing New Sections

### Requirements for New Categories

New sections require a higher bar than individual tool additions, as they expand the organizational taxonomy of the list. The process is governed by the "5-tool rule" specified in [CONTRIBUTING.md:12]().

**Prerequisites:**

| Requirement | Specification | Rationale |
|-------------|---------------|-----------|
| **Minimum Tools** | ≥ 5 eligible tools identified | Demonstrates clear sub-domain need |
| **Tool Eligibility** | Each tool meets standard criteria (1000 stars, active, etc.) | Ensures quality of new section |
| **Discussion First** | Open issue before PR | Allows community input on categorization |
| **Clear Need** | Distinct from existing sections | Prevents redundant organization |

### New Section Workflow

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant GH as "GitHub Issues"
    participant M as "Maintainers"
    participant COM as "Community"
    
    C->>C: "Identify potential new section"
    C->>C: "Research ≥ 5 tools meeting criteria"
    
    C->>GH: "Open issue proposing new section"
    Note over GH: "Issue includes:<br/>• Section name<br/>• List of 5+ tools<br/>• Justification for category"
    
    GH->>M: "Notify maintainers"
    M->>GH: "Provide initial feedback"
    
    GH->>COM: "Community discussion"
    COM->>GH: "Comments and suggestions"
    
    alt "Discussion reaches consensus (few exchanges)"
        M->>GH: "Approve new section"
        GH->>C: "Approved - proceed with PR"
        C->>GH: "Create PR adding section"
    else "Discussion becomes prolonged"
        M->>GH: "Close issue (Limited Discussions policy)"
        Note over GH,C: "Proposal rejected due to<br/>extended debate"
    end
```

**Diagram: New Section Proposal Sequence**

### Example Issue Template

While not enforced by a formal template, new section proposals should include:

```markdown
## Proposed Section Name
[e.g., "Graph Neural Networks"]

## Identified Tools (minimum 5)
1. Tool A - [URL] - X stars, last updated [date]
2. Tool B - [URL] - Y stars, last updated [date]
3. Tool C - [URL] - Z stars, last updated [date]
4. Tool D - [URL] - W stars, last updated [date]
5. Tool E - [URL] - V stars, last updated [date]

## Justification
[Explain why this deserves a separate section and how it differs from existing categories]
```

**Sources:** [CONTRIBUTING.md:12]()

---

## Review Process and Policies

### Three-Stage Review Pipeline

The review process follows a structured sequence defined in [CONTRIBUTING.md:14-18]():

```mermaid
graph LR
    SUBMIT["Submission<br/>(PR or Issue)"]
    
    STAGE1["Stage 1:<br/>Initial Feedback"]
    STAGE2["Stage 2:<br/>Decision Making"]
    STAGE3["Stage 3:<br/>Limited Discussions"]
    
    PROVIDE_FEEDBACK["Maintainer provides<br/>initial feedback"]
    EVALUATE["Evaluate against<br/>criteria"]
    
    QUICK_DECISION["Quick decision<br/>(few exchanges)"]
    EXTENDED_DEBATE["Extended debate<br/>(many exchanges)"]
    
    ACCEPT["Accept and Merge"]
    REJECT_CRITERIA["Reject - Criteria not met"]
    REJECT_DISCUSSION["Reject - Discussion too long"]
    
    SUBMIT --> STAGE1
    STAGE1 --> PROVIDE_FEEDBACK
    PROVIDE_FEEDBACK --> STAGE2
    
    STAGE2 --> EVALUATE
    EVALUATE --> QUICK_DECISION
    EVALUATE --> EXTENDED_DEBATE
    
    QUICK_DECISION --> ACCEPT
    QUICK_DECISION --> REJECT_CRITERIA
    
    EXTENDED_DEBATE --> STAGE3
    STAGE3 --> REJECT_DISCUSSION
```

**Diagram: Three-Stage Review Pipeline**

### Stage 1: Initial Feedback

Maintainers provide initial assessment of the contribution, typically addressing:

- Whether the tool meets star threshold (1000+)
- Active maintenance verification
- Appropriate section placement
- Alphabetical ordering compliance

**Implementation:** [CONTRIBUTING.md:16]()

### Stage 2: Decision Making

Maintainers make a determination based on the feedback. The decision criteria include:

- **Technical Criteria:** Does the tool meet all checklist requirements?
- **Community Need:** Is there demonstrated value in adding this tool/section?
- **Discussion Efficiency:** Can consensus be reached quickly?

As stated in [CONTRIBUTING.md:17](): *"The decision might not be perfect, but it is necessary to move forward."* This acknowledges that curation involves subjective judgment while maintaining forward momentum.

### Stage 3: Limited Discussions Policy

The "Limited Discussions" policy is a critical governance mechanism to manage maintainer workload:

> "If discussions become prolonged or extend beyond a few exchanges, the proposed changes may be rejected, and the PR or issue will be closed."
>
> — [CONTRIBUTING.md:18]()

**Policy Rationale:**

| Aspect | Justification |
|--------|---------------|
| **Maintainer bandwidth** | Prevents endless debates on marginal additions |
| **Decision velocity** | Enables quick curation decisions |
| **Quality bar enforcement** | Discourages lobbying for borderline tools |
| **Community health** | Avoids contentious arguments |

**Practical Threshold:** "Few exchanges" typically means 2-3 rounds of discussion. Beyond this, the contribution is likely borderline or contentious.

**Sources:** [CONTRIBUTING.md:14-19]()

---

## Contribution Infrastructure Files

### File Location Mapping

```mermaid
graph TB
    ROOT["Repository Root<br/>(EthicalML/awesome-production-machine-learning)"]
    
    CONTRIB["CONTRIBUTING.md<br/>Line 1-20<br/>Main guidelines document"]
    
    GH_DIR[".github/ directory"]
    WORKFLOWS_DIR[".github/workflows/"]
    
    PR_TEMPLATE["PULL_REQUEST_TEMPLATE.md<br/>Line 1-16<br/>PR checklist template"]
    
    README["README.md<br/>Target file for all contributions<br/>Contains 23 tool categories"]
    
    ROOT --> CONTRIB
    ROOT --> GH_DIR
    ROOT --> README
    
    GH_DIR --> WORKFLOWS_DIR
    WORKFLOWS_DIR --> PR_TEMPLATE
    
    style CONTRIB fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PR_TEMPLATE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style README fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Diagram: Contribution Documentation File Structure**

### File Responsibilities

| File | Purpose | Key Content | Lines Referenced |
|------|---------|-------------|------------------|
| `CONTRIBUTING.md` | Primary guidelines | Philosophy, criteria, review process | [CONTRIBUTING.md:1-20]() |
| `.github/workflows/PULL_REQUEST_TEMPLATE.md` | PR template | Description prompt, 4-item checklist | [.github/workflows/PULL_REQUEST_TEMPLATE.md:1-16]() |
| `README.md` | Contribution target | 23 categories of tools | See [MLOps Tool Categories](#2) |

**Sources:** [CONTRIBUTING.md:1-20](), [.github/workflows/PULL_REQUEST_TEMPLATE.md:1-16]()

---

## Getting Help

For questions about the contribution process:

1. **Read this documentation first** - Most questions are answered here
2. **Review existing PRs** - See how others have successfully contributed
3. **Open an issue** - Use the GitHub issue tracker for specific questions

As stated in [CONTRIBUTING.md:19]():
> "If you have any questions, feel free to [open an issue](https://github.com/EthicalML/awesome-production-machine-learning/issues/new)."

**Related Resources:**
- For repository structure and organization: See [Overview](#1)
- For category definitions: See [MLOps Tool Categories](#2)
- For automated release systems: See [Repository Infrastructure](#4)
- For licensing requirements: See [Licensing and Citation](#5)

**Sources:** [CONTRIBUTING.md:19]()

---

