<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 7 Contributing & Development · fetched 2026-11-19 -->

# Contributing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)

</details>



This page provides a high-level guide to contributing feedback and understanding repository automation. The available issue forms cover bug reports and feature requests, while Dependabot is configured to check for updates to GitHub Actions and Docker dependencies on a weekly schedule. [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

For details, see [Bug Reporting](#7.1), [Feature Requests](#7.2), [Issue Triage & Automation](#7.3), [Release & Distribution Process](#7.4), and [Container Image Publishing](#7.5).

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

## Contribution Model

The issue templates provide structured entry points for bug reports and feature requests. Both forms add the `triage` label to submissions. For the reporting process and required information, see [Bug Reporting](#7.1) and [Feature Requests](#7.2). [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5]()

### Contribution Entry Points

**Diagram: Feedback forms and repository configuration**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Bug["Bug report"]
        Feature["Feature request"]
        Weekly["Weekly dependency checks"]
    end

    subgraph "CodeEntitySpace"
        BugForm[".github/ISSUE_TEMPLATE/bug_report.yml"]
        FeatureForm[".github/ISSUE_TEMPLATE/feature_request.yml"]
        Dependabot[".github/dependabot.yml"]
    end

    subgraph "ConfiguredBehavior"
        TriageBug["labels: triage"]
        TriageFeature["labels: triage"]
        Actions["package-ecosystem: github-actions"]
        Docker["package-ecosystem: docker"]
    end

    Bug --> BugForm
    Feature --> FeatureForm
    BugForm --> TriageBug
    FeatureForm --> TriageFeature
    Weekly --> Dependabot
    Dependabot --> Actions
    Dependabot --> Docker
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

## Issue Templates & Data Requirements

The repository uses YAML issue forms to collect bug reports and feature suggestions. The forms ask contributors for different information; the child pages explain their processes in more detail. [.github/ISSUE_TEMPLATE/bug_report.yml:1-48](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-33]()

### Bug Reporting

The bug form requests a description, affected version, reproduction steps, expected behavior, and additional context such as logs and environment details. For details, see [Bug Reporting](#7.1). [.github/ISSUE_TEMPLATE/bug_report.yml:12-48]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:12-48]()

### Feature Requests

The feature form requests a description of the feature or problem, a proposed solution, example prompts or workflows, and additional context. For details, see [Feature Requests](#7.2). [.github/ISSUE_TEMPLATE/feature_request.yml:11-33]()

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:11-33]()

## Development & Automation Overview

The provided repository configuration shows two relevant automation inputs: issue forms that apply the `triage` label and Dependabot settings for scheduled dependency updates. Detailed issue lifecycle automation, releases, and container publishing are covered on their respective child pages. [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

### Automation to Code Mapping

| Area | Code entity | Configured behavior |
|---|---|---|
| Bug intake | `.github/ISSUE_TEMPLATE/bug_report.yml` | Bug form adds the `triage` label. [.github/ISSUE_TEMPLATE/bug_report.yml:1-5]() |
| Feature intake | `.github/ISSUE_TEMPLATE/feature_request.yml` | Feature form adds the `triage` label. [.github/ISSUE_TEMPLATE/feature_request.yml:1-5]() |
| Dependency updates | `.github/dependabot.yml` | Weekly GitHub Actions and Docker updates, each with a seven-day default cooldown. [.github/dependabot.yml:1-14]() |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

### Issue Lifecycle Automation

The configuration provided here establishes the `triage` label on issues submitted through the bug and feature forms. Other issue lifecycle automation is documented in [Issue Triage & Automation](#7.3). [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5]()

**Diagram: Form submission and configured dependency updates**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BugReport["Submit bug report"]
        FeatureRequest["Submit feature request"]
        DependencyMaintenance["Maintain dependencies"]
    end

    subgraph "CodeEntitySpace"
        BugYml[".github/ISSUE_TEMPLATE/bug_report.yml"]
        FeatureYml[".github/ISSUE_TEMPLATE/feature_request.yml"]
        DependabotYml[".github/dependabot.yml"]
    end

    subgraph "ConfiguredBehavior"
        BugTriage["labels: triage"]
        FeatureTriage["labels: triage"]
        WeeklyActions["github-actions: weekly"]
        WeeklyDocker["docker: weekly"]
    end

    BugReport --> BugYml --> BugTriage
    FeatureRequest --> FeatureYml --> FeatureTriage
    DependencyMaintenance --> DependabotYml
    DependabotYml --> WeeklyActions
    DependabotYml --> WeeklyDocker
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [.github/dependabot.yml:1-14]()

## Release & Distribution Process

Release workflows and distribution details are covered in [Release & Distribution Process](#7.4). The provided Dependabot configuration schedules weekly updates for GitHub Actions and Docker dependencies; it does not describe release automation. [.github/dependabot.yml:1-14]()

Sources: [.github/dependabot.yml:1-14]()

---

