<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 10 Community & Contribution · fetched 2026-11-13 -->

# Community & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/moderation_report.yml](.github/ISSUE_TEMPLATE/moderation_report.yml)
- [.github/ISSUE_TEMPLATE/new_subagent.yml](.github/ISSUE_TEMPLATE/new_subagent.yml)

</details>



This page outlines the guidelines for engaging with the `claude-code-workflows` community and contributing to the ecosystem of 80 plugins, 185 agents, 153 skills, and 100 commands. The project relies on a structured contribution model to maintain the quality of the four-tier model strategy and multi-agent orchestration patterns.

For details on the technical architecture, see [Core Concepts](#2). For installation, see [Getting Started](#3).

## Community Standards

All participants are expected to follow the [Code of Conduct](.github/CODE_OF_CONDUCT.md:1-76)(). We pledge to make participation a harassment-free experience by using welcoming language, being respectful of differing viewpoints, and focusing on what is best for the community [.github/CODE_OF_CONDUCT.md:3-18]().

### Acceptable vs. Unacceptable Behavior

| Category | Examples |
| :--- | :--- |
| **Acceptable** | Empathy, constructive criticism, inclusive language [.github/CODE_OF_CONDUCT.md:13-18]() |
| **Unacceptable** | Hate speech, doxxing, LLM-generated spam, trolling [.github/CODE_OF_CONDUCT.md:22-34]() |

**Enforcement:** Violations can result in warnings, temporary restrictions, or permanent bans [.github/CODE_OF_CONDUCT.md:47-52](). Reports should be filed using the `moderation` label [.github/CODE_OF_CONDUCT.md:41]().

**Sources:** [.github/CODE_OF_CONDUCT.md:1-76]()

## Reporting Issues & Bugs

Technical bugs regarding existing subagents or the orchestration framework should be reported using the **Bug Report** template [.github/ISSUE_TEMPLATE/bug_report.yml:2-4](). This ensures maintainers have the necessary context to reproduce and fix issues.

*   **Preliminary Checks:** Ensure the issue isn't a duplicate and adheres to the Code of Conduct [.github/ISSUE_TEMPLATE/bug_report.yml:22-27]().
*   **Required Info:** Affected subagent (e.g., `python-pro`), reproduction steps, and expected vs. actual behavior [.github/ISSUE_TEMPLATE/bug_report.yml:31-68]().

For details, see [Reporting Issues & Bugs](#10.1).

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-76]()

## Proposing New Plugins & Features

New capabilities are introduced through two distinct workflows: **Feature Requests** for existing agents and **New Subagent Proposals** for entirely new domains [.github/ISSUE_TEMPLATE/feature_request.yml:13-15]().

### Proposal Requirements
Proposals for new agents (e.g., `blockchain-developer`) require:
*   **Unique Value Proposition:** How it differs from the 185 existing agents [.github/ISSUE_TEMPLATE/new_subagent.yml:53-61]().
*   **Domain Expertise:** Evidence of the proposer's experience in the specialized area [.github/ISSUE_TEMPLATE/new_subagent.yml:108-117]().
*   **Example Interactions:** Mock dialogues showing how the agent handles specific tasks [.github/ISSUE_TEMPLATE/new_subagent.yml:90-105]().

For details, see [Proposing New Plugins & Features](#10.2).

**Sources:** [.github/ISSUE_TEMPLATE/new_subagent.yml:1-127](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-82]()

## Contributing to the Repository

Technical contributions include bug fixes, performance optimizations, and documentation improvements [.github/CONTRIBUTING.md:13-18](). All contributions must follow the established multi-tier architecture and progressive disclosure patterns.

### Contribution Workflow

```mermaid
graph TD
    "Start"["Start"] --> "Issue"["Create/Find Issue"]
    "Issue" --> "Fork"["Fork & Branch"]
    "Fork" --> "Implement"["Implement Changes"]
    "Implement" --> "Quality"["PluginEval Certification"]
    "Quality" --> "PR"["Submit Pull Request"]
    "PR" --> "Review"["Maintainer Review"]
    "Review" --> "Merge"["Merge to Main"]

    subgraph "Quality Standards"
        "Implement" -.-> "Prompt"["Structured Prompting"]
        "Implement" -.-> "Safety"["Safety Considerations"]
    end
```

**Sources:** [.github/CONTRIBUTING.md:33-55](), [.github/CONTRIBUTING.md:76-85]()

### Authoring Conventions
Contributors must adhere to:
1.  **Clear Specialization:** Agents must have a specific domain (e.g., `database-optimizer`) [.github/CONTRIBUTING.md:80]()
2.  **Standard Formatting:** Consistent YAML frontmatter and Markdown sections [.github/CONTRIBUTING.md:90]()
3.  **CI/CD Integration:** New plugins must pass `PluginEval` scoring and certification (Refer to [PluginEval Quality Framework](#8) for details).

For technical authoring details, see [Contributing to the Repository](#10.4).

**Sources:** [.github/CONTRIBUTING.md:1-141]()

## Community Engagement

The project uses several channels for coordination:
*   **GitHub Discussions:** For brainstorming, Q&A, and general feedback [.github/ISSUE_TEMPLATE/config.yml:4-6]().
*   **Moderation Reports:** For reporting Code of Conduct violations [.github/ISSUE_TEMPLATE/moderation_report.yml:3-5]().
*   **Wiki:** For comprehensive technical documentation and architectural guides.

### Community Interaction Map

```mermaid
graph LR
    "User"["Community Member"] -- "Questions" --> "Discussions"["GitHub Discussions"]
    "User" -- "Bugs" --> "BugReport"["ISSUE_TEMPLATE/bug_report.yml"]
    "User" -- "New Ideas" --> "FeatureRequest"["ISSUE_TEMPLATE/feature_request.yml"]
    "User" -- "Violations" --> "ModReport"["ISSUE_TEMPLATE/moderation_report.yml"]
    
    "Discussions" --> "Maintainers"["Repository Maintainers"]
    "BugReport" --> "Maintainers"
    "FeatureRequest" --> "Maintainers"
    "ModReport" --> "Maintainers"
```

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-13](), [.github/ISSUE_TEMPLATE/moderation_report.yml:1-119]()

For more information on community standards, see [Community Guidelines & Code of Conduct](#10.3).

---

