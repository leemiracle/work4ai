<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/cursor · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-issue.md](.github/ISSUE_TEMPLATE/new-issue.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the Cursor project. It serves as a reference for onboarding engineers to understand the terminology used in documentation, issue tracking, and communication.

## Core Concepts

### Forum-First Reporting
Cursor utilizes a "Forum-First" approach for community engagement and bug tracking. While GitHub is used for hosting the codebase, the primary destination for user-facing issues is the community forum.

*   **Forum**: The central hub for bug reports, feature requests, and user feedback located at `forum.cursor.com` [README.md:3-3](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().
*   **GitHub Issues**: Used secondary to the forum. Issue templates explicitly redirect users to the forum for faster response times [.github/ISSUE_TEMPLATE/new-issue.md:3-4]().

### Security Protocols
Terms related to the protection of user data and the reporting of system vulnerabilities.

*   **Vulnerability Disclosure Policy (VDP)**: The formal process for reporting security flaws [SECURITY.md:1-3]().
*   **Security Reports Email**: The private channel (`security-reports@cursor.com`) designated for reporting vulnerabilities to avoid public disclosure before a fix is available [SECURITY.md:9-9]().
*   **Critical Incident**: A high-severity security event that triggers mandatory email notification to all affected users [SECURITY.md:11-11]().

---

## Natural Language to Code Entity Mapping

The following diagrams illustrate how conceptual terms used in the Cursor ecosystem map to specific files and operational procedures in the repository.

### Mapping: User Feedback Loop
This diagram bridges the natural language concept of "Reporting a Bug" to the specific code entities and external platforms involved.

Title: Feedback Loop Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserBugReport"["User discovers a bug"]
        "FeatureReq"["User wants a feature"]
    end

    subgraph "Code Entity Space"
        "ForumLink"["forum.cursor.com"]
        "IssueTemplate"["/github/ISSUE_TEMPLATE/new-issue.md"]
        "README"["README.md"]
    end

    "UserBugReport" --> "IssueTemplate"
    "FeatureReq" --> "IssueTemplate"
    "IssueTemplate" -- "Redirects to" --> "ForumLink"
    "README" -- "Links to" --> "ForumLink"
```
**Sources:** [README.md:3-3](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

### Mapping: Security Reporting Pipeline
This diagram bridges the concept of "Security Vulnerability" to the internal handling logic and documentation.

Title: Security Communication Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "VulnFound"["Vulnerability Found"]
        "CriticalEvent"["Critical Security Incident"]
    end

    subgraph "Code Entity Space"
        "SecurityPolicy"["SECURITY.md"]
        "SecurityEmail"["security-reports@cursor.com"]
        "UserEmailNotify"["Email Notification System"]
    end

    "VulnFound" -- "Consults" --> "SecurityPolicy"
    "SecurityPolicy" -- "Directs to" --> "SecurityEmail"
    "CriticalEvent" -- "Triggers" --> "UserEmailNotify"
```
**Sources:** [SECURITY.md:1-13](), [README.md:21-21]()

---

## Technical Terminology Table

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Cursor Features** | The specific AI-powered capabilities (e.g., Tab, Composer, Chat) documented on the marketing site. | [README.md:9-11]() |
| **Responsible Disclosure** | The practice of reporting security vulnerabilities privately to the maintainers. | [SECURITY.md:13-13]() |
| **Public Issues** | GitHub issues that are visible to everyone; specifically forbidden for security reports. | [SECURITY.md:7-7]() |
| **Critical Incident Notification** | The automated or manual process of alerting users via email during a breach. | [SECURITY.md:11-11]() |

**Sources:** [README.md:9-11](), [SECURITY.md:7-13]()

## Domain Abbreviations

*   **VDP**: Vulnerability Disclosure Policy. Found in [SECURITY.md:1-1]().
*   **GH Issues**: Short for GitHub Issues. Referenced as the secondary feedback channel in [.github/ISSUE_TEMPLATE/new-issue.md:11-11]().

**Sources:** [SECURITY.md:1-1](), [.github/ISSUE_TEMPLATE/new-issue.md:11-11]()