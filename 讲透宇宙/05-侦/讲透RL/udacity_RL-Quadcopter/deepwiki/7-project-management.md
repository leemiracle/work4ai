<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/RL-Quadcopter · page 7 Project Management · fetched 2026-12-07 -->

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/manual.yml](.github/workflows/manual.yml)
- [CODEOWNERS](CODEOWNERS)

</details>



## Purpose and Scope

This document covers the project management infrastructure for the RL-Quadcopter repository, including automated workflows, code ownership policies, and maintenance procedures. The system implements automated JIRA ticket creation for pull requests and enforces code review requirements through GitHub's CODEOWNERS mechanism.

For information about the build system and package management, see [Build System](#6). For development workflows and iteration cycles, see [Development Workflow](#5).

## Code Ownership Structure

The repository implements a centralized code ownership model where all files are owned by the Udacity content team. This ensures consistent review processes and maintains quality standards across the entire codebase.

### Ownership Configuration

The ownership structure is defined in a single configuration file that applies universal ownership rules:

```mermaid
graph TB
    subgraph "Repository Structure"
        Root["* (All Files)"]
        Agents["agents/"]
        Tasks["tasks/"]
        Config["CMakeLists.txt"]
        Launch["launch/"]
        Workflows[".github/workflows/"]
    end
    
    subgraph "Code Ownership"
        Team["@udacity/active-public-content"]
        ReviewProcess["Automated Review Assignment"]
        Approvals["Required Approvals"]
    end
    
    subgraph "Review Enforcement"
        PR["Pull Request"]
        Assignment["Team Assignment"]
        Review["Code Review"]
        Merge["Merge Protection"]
    end
    
    Root --> Team
    Agents --> Team
    Tasks --> Team
    Config --> Team
    Launch --> Team
    Workflows --> Team
    
    Team --> ReviewProcess
    ReviewProcess --> Assignment
    Assignment --> Review
    Review --> Approvals
    Approvals --> Merge
    
    PR --> Assignment
```

The ownership configuration ensures that any changes to the repository require review from the designated team members before being merged.

**Sources:** [CODEOWNERS:1]()

## GitHub Actions Workflow

The repository implements an automated project management workflow that integrates GitHub pull requests with JIRA issue tracking. This workflow ensures that all pull requests are tracked in the project management system.

### Workflow Architecture

```mermaid
graph TD
    subgraph "GitHub Events"
        PR_Events["Pull Request Events"]
        PR_Assigned["assigned"]
        PR_Opened["opened"]
        PR_Reopened["reopened"]
        Manual_Trigger["workflow_dispatch"]
    end
    
    subgraph "Workflow Execution"
        Ubuntu["ubuntu-latest runner"]
        Checkout["actions/checkout@master"]
        Login["atlassian/gajira-login@master"]
        Create["atlassian/gajira-create@master"]
    end
    
    subgraph "JIRA Integration"
        Auth["JIRA Authentication"]
        Project["CONUPDATE Project"]
        TaskType["Task Issue Type"]
        Components["nd101 - Deep Learning ND"]
    end
    
    subgraph "Ticket Creation"
        Summary["PR Summary Generation"]
        Description["PR Description Mapping"]
        Fields["Custom Field Population"]
        Labels["GitHub Labels"]
    end
    
    PR_Events --> PR_Assigned
    PR_Events --> PR_Opened
    PR_Events --> PR_Reopened
    Manual_Trigger --> Ubuntu
    
    PR_Assigned --> Ubuntu
    PR_Opened --> Ubuntu
    PR_Reopened --> Ubuntu
    
    Ubuntu --> Checkout
    Checkout --> Login
    Login --> Auth
    Auth --> Create
    
    Create --> Project
    Create --> TaskType
    Create --> Components
    Create --> Summary
    Create --> Description
    Create --> Fields
    Create --> Labels
```

### Workflow Configuration

The workflow is configured to trigger on specific pull request events and can also be manually executed. The key configuration parameters include:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `project` | `CONUPDATE` | Target JIRA project for ticket creation |
| `issuetype` | `Task` | Type of JIRA issue to create |
| `priority` | `4` | Priority level for created tickets |
| `components` | `nd101 - Deep Learning ND` | Component classification |
| `labels` | `github` | Identification labels for tickets |

### Authentication and Security

The workflow uses GitHub secrets for secure authentication with JIRA:

- `JIRA_BASE_URL`: Base URL for the JIRA instance
- `JIRA_USER_EMAIL`: Email address for JIRA authentication
- `JIRA_API_TOKEN`: API token for secure access

### Ticket Content Generation

The workflow automatically generates structured ticket content based on pull request information:

```mermaid
graph LR
    subgraph "GitHub PR Data"
        PR_Number["github.event.number"]
        PR_Title["github.event.pull_request.title"]
        PR_Description["github.event.pull_request.description"]
        Repo_Name["github.repository"]
    end
    
    subgraph "JIRA Ticket Fields"
        Summary["Ticket Summary"]
        Description["Ticket Description"]
        Custom_Fields["Custom Fields"]
    end
    
    subgraph "Generated Content"
        Structured_Summary["GitHub PR - nd101 v5 Deep Learning | Repo: {repo} | PR# {number}"]
        Structured_Description["Repo link + PR details + Resolution instructions"]
        Classroom_Link["customfield_16449: Udacity Classroom Link"]
        Resolution_Field["customfield_16450: Resolve the PR"]
    end
    
    PR_Number --> Summary
    PR_Title --> Summary
    Repo_Name --> Summary
    Summary --> Structured_Summary
    
    PR_Number --> Description
    PR_Title --> Description
    PR_Description --> Description
    Repo_Name --> Description
    Description --> Structured_Description
    
    Custom_Fields --> Classroom_Link
    Custom_Fields --> Resolution_Field
```

**Sources:** [.github/workflows/manual.yml:1-47]()

## Project Maintenance Procedures

The project management system is designed to automate routine maintenance tasks while ensuring proper oversight and tracking.

### Pull Request Lifecycle

The automated workflow integrates with the standard GitHub pull request lifecycle:

1. **Creation**: When a pull request is opened, assigned, or reopened
2. **Ticket Generation**: Automatic JIRA ticket creation with structured content
3. **Review Assignment**: Code owners are automatically assigned for review
4. **Tracking**: JIRA ticket provides external tracking and management
5. **Resolution**: Ticket resolution linked to pull request completion

### Maintenance Responsibilities

| Role | Responsibility | Implementation |
|------|---------------|----------------|
| Code Owners | Review all changes | CODEOWNERS file enforcement |
| Workflow System | Create tracking tickets | GitHub Actions automation |
| Project Managers | Monitor JIRA tickets | CONUPDATE project dashboard |
| Contributors | Follow PR process | Standard GitHub workflow |

### Quality Assurance

The system implements several quality assurance measures:

- **Universal Code Review**: All files require review from `@udacity/active-public-content`
- **Automated Tracking**: Every pull request generates a corresponding JIRA ticket
- **Structured Documentation**: Tickets include comprehensive PR information
- **Priority Management**: Tickets are assigned appropriate priority levels
- **Component Classification**: Issues are categorized within the Deep Learning nanodegree component

**Sources:** [CODEOWNERS:1](), [.github/workflows/manual.yml:34-43]()

---

