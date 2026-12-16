<!-- source: DeepWiki mcp.deepwiki.com · repo user1342/Awesome-Android-Reverse-Engineering · page 3 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)

</details>



This page describes how to contribute to the Awesome Android Reverse Engineering repository — covering the pull request workflow, issue submission process, and the governance files that structure community participation. For the full text of the Code of Conduct and its enforcement tiers, see [Code of Conduct](#3.1). For the security vulnerability disclosure process, see [Security Policy](#3.2).

---

## Overview

All forms of contribution are accepted and governed by the same rules: participation is subject to the [Code of Conduct](.github/CODE_OF_CONDUCT.md) regardless of the contribution type.

There are two primary contribution paths:

| Contribution Type | Mechanism |
|---|---|
| Add/fix content or documentation | Fork → change → pull request |
| Report a bug or suggest a feature | GitHub issue tracker |

Sources: [.github/CONTRIBUTING.md:1-20]()

---

## Fork-and-Pull-Request Workflow

**Contribution flow diagram:**

```mermaid
flowchart TD
    F["Fork repository on GitHub"]
    C["Make changes locally\n(e.g. add resource to README.md)"]
    PR["Open Pull Request\nagainst upstream repository"]
    T["Fill out pull_request_template.md\nchecklist"]
    R["Maintainer review"]
    M["Merge"]
    CL["Close with feedback"]

    F --> C
    C --> PR
    PR --> T
    T --> R
    R -->|"approved"| M
    R -->|"changes requested"| CL
```

Sources: [.github/CONTRIBUTING.md:9-14](), [.github/pull_request_template.md:1-26]()

### Pull Request Template

When opening a PR, GitHub automatically populates the body with the contents of [.github/pull_request_template.md:1-26](). The template requires three sections:

**1. Proposed Changes** — A free-text description explaining the rationale for the change and a link to any related issue.

**2. Type of Change** — One or more of the following must be checked:

| Checkbox Label | Meaning |
|---|---|
| `Bugfix` | Non-breaking fix for an existing issue |
| `New feature` | Non-breaking addition of functionality |
| `Breaking change` | Fix or feature that alters existing behavior |
| `Documentation Update` | Changes not covered by the above |

**3. Checklist** — Pre-merge verification items:

| Item | Description |
|---|---|
| Read `CONTRIBUTING.md` | Confirms contributor has read contribution guidelines |
| Added tests | Proof that the fix or feature is effective |
| Added documentation | Any documentation required for the change |

Sources: [.github/pull_request_template.md:1-26]()

---

## Issue Tracker

Bugs and feature requests are submitted via the GitHub issue tracker. Two structured templates are provided.

### File Map: Governance and Contribution Files

```mermaid
graph TD
    CONTRIB[".github/CONTRIBUTING.md\n(entry point for contributors)"]
    PR[".github/pull_request_template.md\n(PR body template)"]
    BUG[".github/ISSUE_TEMPLATE/bug_report.yaml\n(bug report form)"]
    FEAT[".github/ISSUE_TEMPLATE/feature_request.yaml\n(feature request form)"]
    COC[".github/CODE_OF_CONDUCT.md\n(community standards)"]

    CONTRIB -->|"references"| PR
    CONTRIB -->|"references"| COC
    CONTRIB -->|"links to"| BUG
    CONTRIB -->|"links to"| FEAT
```

Sources: [.github/CONTRIBUTING.md:1-20](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-62](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-20]()

### Bug Report (`bug_report.yaml`)

The bug report form [.github/ISSUE_TEMPLATE/bug_report.yaml:1-62]() is structured as follows:

| Field | Required | Description |
|---|---|---|
| `contact` | No | Contact email for follow-up |
| `what-happened` | Yes | Free-text description of the bug |
| `browsers` | Yes | Dropdown: Firefox, Chrome, Safari, Edge |
| `operating-systems` | Yes | Dropdown: Linux, Windows, Mac, Other |
| `logs` | No | Shell-rendered code block for reproduction steps |

Issues created from this template are auto-labeled with `bug` and `triage`.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-62]()

### Feature Request (`feature_request.yaml`)

The feature request form [.github/ISSUE_TEMPLATE/feature_request.yaml:1-20]() is simpler:

| Field | Required | Description |
|---|---|---|
| `Suggestion` | Yes | Free-text description of the requested feature or new resource |

Issues created from this template are auto-labeled with `enhancement`.

Sources: [.github/ISSUE_TEMPLATE/feature_request.yaml:1-20]()

---

## Code of Conduct

All contributors — regardless of the contribution type — are bound by the [Contributor Covenant Code of Conduct](.github/CODE_OF_CONDUCT.md). This applies in all community spaces and when officially representing the project in public.

The key behavioral standards are:

**Acceptable behavior includes:**
- Demonstrating empathy and kindness
- Respectful treatment of differing opinions
- Giving and accepting constructive feedback
- Accepting responsibility for mistakes

**Unacceptable behavior includes:**
- Sexualized language or imagery
- Trolling, insults, or personal attacks
- Public or private harassment
- Publishing others' private information without permission

Enforcement follows a four-tier ladder. For the full text and tier descriptions, see [Code of Conduct](#3.1).

Sources: [.github/CODE_OF_CONDUCT.md:1-128](), [.github/CONTRIBUTING.md:6-6]()

---

