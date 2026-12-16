<!-- source: DeepWiki mcp.deepwiki.com · repo dailydotdev/daily · page 4 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/---bug-report.yml](.github/ISSUE_TEMPLATE/---bug-report.yml)
- [.github/ISSUE_TEMPLATE/---feature-request.yaml](.github/ISSUE_TEMPLATE/---feature-request.yaml)
- [README.md](README.md)

</details>



This document outlines how to contribute to the daily.dev project, providing comprehensive guidelines for developers who want to help improve the platform. It covers all aspects of the contribution process, from reporting bugs and suggesting features to submitting code changes.

For information about setting up your development environment, see [Development Setup](#3.2).

## Overview of Contributing to daily.dev

daily.dev welcomes contributions of various types from the community. Whether you're fixing bugs, adding features, improving documentation, or suggesting enhancements, your contributions help make daily.dev better for all developers.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        Bug["Bug Reports"]
        Feature["Feature Requests"]
        Code["Code Contributions"]
        Docs["Documentation"]
    end
    
    subgraph "Contribution Process"
        Setup["Set Up Environment"]
        Develop["Make Changes"]
        Test["Test Changes"]
        Submit["Submit Contribution"]
        Review["Review Process"]
        Merge["Changes Merged"]
    end
    
    Contributor["Developer"] --> Contribution["Choose Contribution Type"]
    Contribution --> Bug
    Contribution --> Feature
    Contribution --> Code
    Contribution --> Docs
    
    Bug --> IssueTemplate["Bug Report Template"]
    Feature --> FeatureTemplate["Feature Request Template"]
    Code --> Setup
    
    Setup --> Develop
    Develop --> Test
    Test --> Submit
    Submit --> Review
    Review --> Merge
```

Sources: [README.md:124-132]()

## Getting Started with Contributions

To begin contributing to daily.dev, you'll need to set up your development environment. The preferred method is using Gitpod, which provides a pre-configured development environment.

### Setting Up Your Development Environment

daily.dev recommends using Gitpod for local development, as it comes pre-configured with all necessary dependencies and settings.

```mermaid
flowchart LR
    Start["Start Contributing"] --> Gitpod["Open in Gitpod"]
    Gitpod --> Environment["Pre-configured Environment"]
    Environment --> Develop["Start Development"]
    
    classDef default stroke:#333,stroke-width:1px;
```

To set up your development environment:

1. Navigate to the daily.dev repository
2. Click the "Open in Gitpod" button
3. Wait for the environment to be initialized
4. Begin working on your changes

**Note:** Some services like Daily Redirector, Daily Monetization, and Authentication services are not available in the local development environment.

Sources: [README.md:119-122]()

## Types of Contributions

### Bug Reports

Bug reports help identify issues in the platform that need to be fixed. When reporting a bug, use the provided template to ensure all necessary information is included.

```mermaid
flowchart TD
    Identify["Identify Bug"] --> CreateIssue["Create GitHub Issue"]
    CreateIssue --> Template["Use Bug Report Template"]
    Template --> Fill["Fill Required Information"]
    Fill --> Submit["Submit Bug Report"]
    Submit --> Review["Team Review"]
    
    classDef default stroke:#333,stroke-width:1px;
```

The bug report template requires the following information:

| Section | Description | Required |
|---------|-------------|----------|
| What went wrong | Detailed description of the issue | Yes |
| Expected behavior | How the system should have behaved | No |
| Steps to reproduce | Step-by-step instructions to reproduce the bug | No |
| Solution proposed | Potential solutions for fixing the issue | No |
| Screenshots | Visual evidence of the bug | No |
| Environment | OS, browser version, etc. | No |
| daily.dev version | Version number of daily.dev | No |
| Additional context | Any other relevant information | No |

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:1-125]()

### Feature Requests

Feature requests allow community members to suggest new functionality for daily.dev. When requesting a feature, use the provided template to clearly articulate your idea.

```mermaid
flowchart TD
    Idea["Feature Idea"] --> CreateIssue["Create GitHub Issue"]
    CreateIssue --> Template["Use Feature Request Template"]
    Template --> Fill["Fill Required Information"]
    Fill --> Submit["Submit Feature Request"]
    Submit --> Review["Team Review"]
    
    classDef default stroke:#333,stroke-width:1px;
```

The feature request template requires the following information:

| Section | Description | Required |
|---------|-------------|----------|
| Concise description | One-line summary of the feature | No |
| Description | Detailed explanation of the requested feature | Yes |
| Solution proposed | How you envision the feature being implemented | No |
| Additional context | Any other relevant information | No |

Sources: [.github/ISSUE_TEMPLATE/---feature-request.yaml:1-58]()

## Code Contribution Process

Contributing code to daily.dev involves a series of steps from setting up your environment to submitting your changes.

```mermaid
flowchart LR
    Fork["Fork Repository"] --> Clone["Clone Repository"]
    Clone --> Setup["Setup Environment"]
    Setup --> Branch["Create Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Test Changes"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Push Changes"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Merge["Merge to Main"]
    
    classDef default stroke:#333,stroke-width:1px;
```

### Repository Structure

Understanding the daily.dev repository structure helps contributors navigate the codebase efficiently:

```mermaid
graph TD
    subgraph "daily.dev Repositories"
        daily["daily - Main repository"] --> Documentation["Central documentation<br/>Community interaction"]
        docs["docs - Documentation"] --> ProductDocs["Product documentation"]
        apps["apps - Frontend monorepo"] --> FrontendProjects["Extension<br/>Web application<br/>UI components"]
        action-devcard["action-devcard"] --> GitHubAction["DevCard GitHub Action"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [README.md:100-116]()

### Pull Request Guidelines

When submitting a pull request:

1. Create a descriptive title that summarizes your changes
2. Reference any related issues
3. Provide a detailed description of your changes
4. Ensure your code passes all tests
5. Follow the code style guidelines
6. Be responsive to feedback and make requested changes

## Documentation Contributions

Improving documentation is a valuable contribution to daily.dev. This includes:

1. Fixing typos or grammar issues
2. Clarifying existing documentation
3. Adding missing documentation
4. Translating documentation to other languages

## Community Guidelines

All contributions to daily.dev must adhere to the project's Code of Conduct and Contributing Guidelines. These guidelines ensure that the community remains respectful, inclusive, and productive.

```mermaid
graph TD
    subgraph "Community Guidelines"
        CoC["Code of Conduct"] --> Respect["Respectful Interaction"]
        CoC --> Inclusive["Inclusive Environment"]
        CoC --> Constructive["Constructive Feedback"]
        
        ContribGuide["Contribution Guidelines"] --> Process["Contribution Process"]
        ContribGuide --> Standards["Quality Standards"]
        ContribGuide --> Practices["Best Practices"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

By submitting an issue or pull request, you agree to follow the project's [Code of Conduct](https://github.com/dailydotdev/.github/blob/master/CODE_OF_CONDUCT.md) and [Contributing Guidelines](https://github.com/dailydotdev/.github/blob/master/CONTRIBUTING.md).

Sources: [.github/ISSUE_TEMPLATE/---bug-report.yml:114-121](), [.github/ISSUE_TEMPLATE/---feature-request.yaml:47-54]()

## Contribution Workflow

The following diagram illustrates the complete workflow for contributing to daily.dev, from identifying an issue to having your changes merged:

```mermaid
stateDiagram-v2
    [*] --> Identify: Identify issue or feature
    Identify --> Setup: Set up development environment
    Setup --> Develop: Make changes
    Develop --> Test: Test your changes
    Test --> Submit: Submit contribution
    Submit --> Review: Team reviews contribution
    Review --> Revise: Make requested changes
    Revise --> Review
    Review --> Merge: Changes accepted
    Merge --> [*]
    
    state Identify {
        Bug --> BugTemplate: Use bug template
        Feature --> FeatureTemplate: Use feature template
        Code --> Fork: Fork repository
    }
    
    state Submit {
        BugReport --> GithubIssue
        FeatureRequest --> GithubIssue
        CodeChange --> PullRequest
    }
```

Sources: [README.md:124-132](), [.github/ISSUE_TEMPLATE/---bug-report.yml:1-125](), [.github/ISSUE_TEMPLATE/---feature-request.yaml:1-58]()

## Conclusion

Contributing to daily.dev is a rewarding way to help improve a platform used by developers around the world. By following the guidelines in this document, you can ensure that your contributions are effective, appreciated, and more likely to be accepted.

Remember that all contributions, no matter how small, are valuable to the project. Whether you're fixing a typo, reporting a bug, or implementing a new feature, your help is appreciated by the daily.dev team and community.

---

