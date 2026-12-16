<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 10 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)

</details>



This document outlines how you can contribute to the Qwen project. We welcome contributions from the community to help improve Qwen models and surrounding tools. Whether you're reporting bugs, requesting features, or suggesting improvements, your input is valuable to the project's development.

## Ways to Contribute

There are several ways you can contribute to the Qwen project:

```mermaid
flowchart TD
    A["Ways to Contribute"] --> B["Report Bugs"]
    A --> C["Request Features"]
    A --> D["Ask Questions"]
    A --> E["Provide Feedback"]
    
    B --> F["GitHub Issues\n(Bug Reports)"]
    C --> G["GitHub Issues\n(Feature Requests)"]
    D --> H["GitHub Discussions"]
    E --> H
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yaml]()

## Reporting Bugs

If you encounter bugs or issues while using Qwen models or tools, please report them by creating a new issue using the bug report template.

### Before Submitting a Bug Report

1. **Check existing issues and discussions** - Search the [Issues](https://github.com/QwenLM/Qwen/issues) and [Discussions](https://github.com/QwenLM/Qwen/discussions) sections to see if the bug has already been reported
2. **Review the FAQ** - Check if your issue is already addressed in the FAQ ([English](https://github.com/QwenLM/Qwen/blob/main/FAQ.md) or [Chinese](https://github.com/QwenLM/Qwen/blob/main/FAQ_zh.md))

### Bug Report Workflow

```mermaid
sequenceDiagram
    participant User
    participant GitHubIssues as "GitHub Issues"
    participant QwenTeam as "Qwen Team"
    
    User->>User: Encounter bug
    User->>GitHubIssues: Search existing issues
    Note over User,GitHubIssues: Check if bug is already reported
    User->>User: Check FAQ
    Note over User: Verify if solution exists
    
    User->>GitHubIssues: Create new bug report
    Note over User,GitHubIssues: Fill template with:<br/>1. Current behavior<br/>2. Expected behavior<br/>3. Reproduction steps<br/>4. Environment details
    
    GitHubIssues->>QwenTeam: Notify team
    QwenTeam->>GitHubIssues: Review and respond
    QwenTeam->>GitHubIssues: Address the issue
    GitHubIssues->>User: Issue resolution
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml]()

### Bug Report Template

When submitting a bug report, please include:

1. **Current Behavior** - A clear description of what the bug is
2. **Expected Behavior** - A description of what you expected to happen
3. **Steps to Reproduce** - Detailed steps to reproduce the behavior
4. **Environment Information**:
   - OS (e.g., Ubuntu 20.04)
   - Python version (e.g., 3.8)
   - Transformers version (e.g., 4.31.0)
   - PyTorch version (e.g., 2.0.1)
   - CUDA version (`python -c 'import torch; print(torch.version.cuda)'`)
5. **Additional Context** - Any other information that might be relevant, including screenshots or logs

You can create a new bug report here: [New Bug Report](https://github.com/QwenLM/Qwen/issues/new?template=bug_report.yaml)

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:29-87]()

## Requesting Features

If you have ideas for new features or improvements to existing functionality, you can submit a feature request.

### Feature Request Workflow

```mermaid
flowchart TD
    A["Identify Need for New Feature"] --> B["Check Existing Requests"]
    B --> C["Create Feature Request"]
    C --> D["Provide Detailed Description"]
    D --> E["Include Basic Example"]
    E --> F["Discuss Drawbacks"]
    F --> G["Note Unresolved Questions"]
    G --> H["Team Reviews Request"]
    
    H --> I{Decision}
    I -->|"Accepted"| J["Implementation"]
    I -->|"Needs Clarification"| K["Feedback Loop"]
    I -->|"Rejected"| L["Closure with Explanation"]
    
    K --> D
```

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml]()

### Feature Request Template

When submitting a feature request, please include:

1. **Summary** - A brief explanation of the feature you're proposing
2. **Basic Example** - Specific examples of how the feature would work
3. **Drawbacks** - Potential drawbacks or negative impacts of implementing the feature
4. **Unresolved Questions** - Any questions or aspects of the feature that still need clarification

You can optionally include:
- Start date for development (if applicable)
- Related implementation PR (if you're working on one)
- Reference to related issues

You can create a new feature request here: [New Feature Request](https://github.com/QwenLM/Qwen/issues/new?template=feature_request.yaml)

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml:18-77]()

## Contribution Process Map

The following diagram illustrates the general contribution process for the Qwen project:

```mermaid
graph TD
    subgraph "Preparation"
        A["Identify Issue or Feature"] --> B["Research Existing Issues/Solutions"]
        B --> C["Prepare Detailed Description"]
    end
    
    subgraph "Submission"
        C --> D["Choose Appropriate Template"]
        D --> E["Create GitHub Issue"]
        E --> F["Provide All Required Information"]
    end
    
    subgraph "Follow-up"
        F --> G["Respond to Questions"]
        G --> H["Track Issue Progress"]
        H --> I["Test Solutions (if applicable)"]
    end
    
    subgraph "Issue Templates"
        J["Bug Report Template"] --- D
        K["Feature Request Template"] --- D
    end
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yaml](), [.github/ISSUE_TEMPLATE/config.yaml]()

## Communication Guidelines

When contributing to the Qwen project, please follow these communication guidelines:

1. **Be Respectful** - Treat all community members with respect and courtesy
2. **Be Clear and Concise** - Provide clear descriptions and information
3. **Use Templates** - Follow the provided issue templates for bug reports and feature requests
4. **Be Patient** - Allow time for maintainers to review and respond to your contributions
5. **Stay Engaged** - Respond to questions or requests for additional information about your issue

## Related Resources

For additional information about using and deploying Qwen models, refer to these related wiki pages:

- For inference methods, see [Inference Guide](#3)
- For fine-tuning approaches, see [Fine-tuning Guide](#4)
- For troubleshooting common issues, see [FAQ](#9)

## Issue Template Structure

The following table outlines the structure of the issue templates used for contributions:

| Template Type | Key Fields | Purpose |
|---------------|------------|---------|
| Bug Report | Current Behavior, Expected Behavior, Steps to Reproduce, Environment | Report bugs and issues with clear reproduction steps |
| Feature Request | Summary, Basic Example, Drawbacks, Unresolved Questions | Propose new features with examples and considerations |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml](), [.github/ISSUE_TEMPLATE/feature_request.yaml]()

By following these guidelines, you can help improve the Qwen project and contribute to its ongoing development. Thank you for your contributions!