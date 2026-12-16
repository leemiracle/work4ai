<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/rl-cheatsheet · page 3 Development Workflows · fetched 2026-12-07 -->

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/manual.yml](.github/workflows/manual.yml)
- [CODEOWNERS](CODEOWNERS)

</details>



## Purpose and Scope

This document describes the development infrastructure and automated workflows that support the RL Cheatsheet repository. It covers the GitHub Actions integration for automated Jira ticket creation and the code ownership governance model that ensures proper review processes for all repository changes.

For information about the educational content generation pipeline, see [Cheatsheet Generation System](#2.2).

## Workflow Architecture Overview

The development workflow system consists of two primary components that work together to ensure proper change management and project tracking:

**Development Workflow Architecture**
```mermaid
graph TB
    subgraph "GitHub Repository"
        PR["Pull Request"]
        CODEOWNERS["CODEOWNERS file"]
        WORKFLOW["manual.yml workflow"]
    end
    
    subgraph "External Systems"
        REVIEWERS["@udacity/active-public-content"]
        JIRA["CONUPDATE Jira Project"]
    end
    
    PR --> CODEOWNERS
    PR --> WORKFLOW
    CODEOWNERS --> REVIEWERS
    WORKFLOW --> JIRA
    
    REVIEWERS --> PR
    JIRA --> PR
```

**Sources:** [.github/workflows/manual.yml:1-47](), [CODEOWNERS:1]()

## GitHub Actions Integration

The repository uses a GitHub Actions workflow named `manual.yml` that automatically creates Jira tickets for pull requests targeting the master branch.

### Workflow Configuration

The workflow is triggered by two events:
- `pull_request_target` events of type `opened` or `reopened` on the master branch
- Manual execution via `workflow_dispatch`

**Workflow Trigger Configuration**
```mermaid
graph LR
    subgraph "Trigger Events"
        PR_OPENED["PR opened"]
        PR_REOPENED["PR reopened"]
        MANUAL["Manual dispatch"]
    end
    
    subgraph "Workflow Execution"
        WORKFLOW_RUN["manual.yml execution"]
    end
    
    PR_OPENED --> WORKFLOW_RUN
    PR_REOPENED --> WORKFLOW_RUN
    MANUAL --> WORKFLOW_RUN
```

**Sources:** [.github/workflows/manual.yml:6-12]()

### Jira Integration Process

The workflow executes a single job called `test-transition-issue` that performs the following steps:

1. **Repository Checkout**: Uses `actions/checkout@master` to access repository content
2. **Jira Authentication**: Uses `atlassian/gajira-login@master` with stored secrets for authentication
3. **Ticket Creation**: Uses `atlassian/gajira-create@master` to create a new Jira task

**Jira Ticket Creation Flow**
```mermaid
sequenceDiagram
    participant PR as "Pull Request"
    participant GHA as "GitHub Actions"
    participant JIRA_AUTH as "gajira-login"
    participant JIRA_CREATE as "gajira-create"
    participant JIRA_SYSTEM as "CONUPDATE Project"
    
    PR->>GHA: "Trigger manual.yml"
    GHA->>JIRA_AUTH: "Authenticate with secrets"
    JIRA_AUTH->>GHA: "Authentication successful"
    GHA->>JIRA_CREATE: "Create ticket with PR details"
    JIRA_CREATE->>JIRA_SYSTEM: "Create Task in CONUPDATE"
    JIRA_SYSTEM->>GHA: "Return ticket ID"
    GHA->>GHA: "Log created issue"
```

**Sources:** [.github/workflows/manual.yml:18-46]()

### Jira Ticket Configuration

The workflow creates tasks in the `CONUPDATE` project with the following configuration:

| Field | Value |
|-------|-------|
| Project | `CONUPDATE` |
| Issue Type | `Task` |
| Component | `nd013 - Self Driving Car Engineer ND` |
| Priority | `4` (Medium) |
| Labels | `github` |
| Custom Field 16449 | `https://classroom.udacity.com/` |
| Custom Field 16450 | `Resolve the PR` |

The ticket summary and description are dynamically populated with pull request metadata:
- Repository name (`github.repository`)
- Pull request number (`github.event.number`)
- Pull request title (`github.event.pull_request.title`)
- Pull request description (`github.event.pull_request.description`)

**Sources:** [.github/workflows/manual.yml:32-43]()

## Code Ownership and Review Process

The repository uses a `CODEOWNERS` file to enforce review requirements for all changes. The configuration is minimal but comprehensive:

```
*           @udacity/active-public-content
```

This configuration ensures that:
- All files in the repository (`*`) require review from the `@udacity/active-public-content` team
- No changes can be merged without approval from this team
- The team is automatically requested as reviewers on all pull requests

**Code Review Flow**
```mermaid
graph TB
    subgraph "Repository Changes"
        FILE_CHANGE["Any file modification"]
        PR_CREATION["Pull Request created"]
    end
    
    subgraph "Review Process"
        CODEOWNERS_TRIGGER["CODEOWNERS enforcement"]
        TEAM_NOTIFICATION["@udacity/active-public-content notified"]
        REVIEW_REQUIRED["Review required"]
    end
    
    subgraph "Completion"
        APPROVAL["Team approval"]
        MERGE["Merge allowed"]
    end
    
    FILE_CHANGE --> PR_CREATION
    PR_CREATION --> CODEOWNERS_TRIGGER
    CODEOWNERS_TRIGGER --> TEAM_NOTIFICATION
    TEAM_NOTIFICATION --> REVIEW_REQUIRED
    REVIEW_REQUIRED --> APPROVAL
    APPROVAL --> MERGE
```

**Sources:** [CODEOWNERS:1]()

## Integrated Development Flow

The complete development workflow combines both the automated Jira integration and the code review process:

**Complete Development Workflow**
```mermaid
graph TB
    subgraph "Developer Actions"
        DEV_CHANGE["Developer modifies files"]
        DEV_PR["Developer creates PR"]
    end
    
    subgraph "Automated Processes"
        WORKFLOW_TRIGGER["manual.yml triggered"]
        JIRA_TICKET["Jira ticket created"]
        REVIEW_REQUEST["Review requested from @udacity/active-public-content"]
    end
    
    subgraph "Review Process"
        TEAM_REVIEW["Team reviews changes"]
        APPROVAL["Approval granted"]
    end
    
    subgraph "Completion"
        MERGE["PR merged"]
        TRACKING["Jira ticket tracks completion"]
    end
    
    DEV_CHANGE --> DEV_PR
    DEV_PR --> WORKFLOW_TRIGGER
    DEV_PR --> REVIEW_REQUEST
    WORKFLOW_TRIGGER --> JIRA_TICKET
    REVIEW_REQUEST --> TEAM_REVIEW
    TEAM_REVIEW --> APPROVAL
    APPROVAL --> MERGE
    JIRA_TICKET --> TRACKING
    MERGE --> TRACKING
```

**Sources:** [.github/workflows/manual.yml:1-47](), [CODEOWNERS:1]()

This integrated approach ensures that all repository changes are properly tracked in Jira for project management purposes while maintaining quality through the mandatory review process by the designated content team.

---

