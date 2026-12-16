<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/cursor · page 4 Community and Support · fetched 2026-11-19 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-issue.md](.github/ISSUE_TEMPLATE/new-issue.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This page provides an overview of how users and contributors can get help, provide feedback, and securely report vulnerabilities within the Cursor ecosystem. Cursor centralizes its community interaction through specialized platforms to ensure efficient communication between users and the development team.

For detailed information on specific topics, see the following child pages:
- **[Support Channels](#4.1)**: Detailed look at the forum-first support strategy.
- **[Issue Reporting Process](#4.2)**: Guidance on using GitHub templates and forum redirection.
- **[Security and Vulnerability Disclosure](#4.3)**: Procedures for reporting security concerns via private channels.

## Support Philosophy and Structure

Cursor employs a deliberate community support strategy that centralizes user interactions through external platforms rather than traditional GitHub-based issue tracking. This approach prioritizes community building and ensures that the development team can manage feedback at scale.

The support structure follows a hub-and-spoke model where the repository's documentation serves as the primary dispatch point, directing users to specialized external resources based on their needs.

### Support Channel Architecture

```mermaid
graph TD
    subgraph "Natural Language Space (User Entry)"
        User["User with Question/Bug"]
        Readme["README.md"]
        SecurityDoc["SECURITY.md"]
    end

    subgraph "Code Entity Space (Repository Assets)"
        IssueTemplate[".github/ISSUE_TEMPLATE/new-issue.md"]
    end

    subgraph "Support Platforms (External)"
        Forum["forum.cursor.com"]
        Email["security-reports@cursor.com"]
        Web["cursor.com/features"]
    end

    User --> Readme
    Readme -- "General Help/Bugs" --> Forum
    Readme -- "Security Issues" --> SecurityDoc
    SecurityDoc -- "Private Disclosure" --> Email
    
    User -- "Attempts GitHub Issue" --> IssueTemplate
    IssueTemplate -- "Redirect Message" --> Forum
    
    Readme -- "Product Info" --> Web
```

Sources: [README.md:1-21](), [SECURITY.md:5-11](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

## Community Engagement Model

The community support model prioritizes `forum.cursor.com` as the primary interaction platform. While GitHub is the home for the code, it is not the primary venue for user troubleshooting.

| Engagement Type | Primary Channel | Secondary Channel | GitHub Role |
|---|---|---|---|
| **Bug Reports** | `forum.cursor.com` | N/A | Redirect via `new-issue.md` |
| **Feature Requests** | `forum.cursor.com` | N/A | Redirect via `new-issue.md` |
| **Security Issues** | `security-reports@cursor.com` | N/A | **Do not use GitHub** |
| **Product Downloads** | `cursor.com` | `README.md` | Documentation link |
| **Feature Info** | `cursor.com/features` | `README.md` | Documentation link |

### User Journey Flow

```mermaid
flowchart TD
    Start["User encounters issue or idea"] --> CheckReadme["Consults README.md"]
    
    CheckReadme -- "Standard Bug/Feature" --> Forum["Post on forum.cursor.com"]
    CheckReadme -- "Security Vulnerability" --> SecurityPath["Check SECURITY.md"]
    
    SecurityPath --> Email["Email security-reports@cursor.com"]
    
    Forum --> Team["Cursor Team & Community Response"]
    Email --> PrivateFix["Internal Remediation & User Notification"]
    
    subgraph "GitHub Interaction"
        Issue["Open GitHub Issue"] --> Template["new-issue.md"]
        Template -- "Redirects" --> Forum
    end
```

Sources: [README.md:3,19-21](), [SECURITY.md:7-11](), [.github/ISSUE_TEMPLATE/new-issue.md:11]()

## Security and Vulnerability Disclosure

Cursor maintains a strict policy regarding security. Unlike general bugs, security vulnerabilities must never be reported through public GitHub issues [README.md:21](). 

The codebase includes a dedicated `SECURITY.md` file that outlines the disclosure process. Key aspects include:
- **Private Reporting**: Reports should be sent to `security-reports@cursor.com` [SECURITY.md:9]().
- **Response Commitment**: The team commits to immediate acknowledgment and rapid fixes for active vulnerabilities [SECURITY.md:11]().
- **Notification**: Critical incidents are communicated directly to affected users via email [SECURITY.md:11]().

For more details, see [Security and Vulnerability Disclosure](#4.3).

Sources: [README.md:19-21](), [SECURITY.md:1-13]()

## Documentation Integration Points

The community support system integrates with the codebase through specific file-based touchpoints:

- **`README.md`**: Acts as the high-level directory for all resources, including the forum, features page, and security policy [README.md:13-21]().
- **`.github/ISSUE_TEMPLATE/new-issue.md`**: A technical gatekeeper that informs users that `forum.cursor.com` is the "main site for reports" and provides the fastest response [ .github/ISSUE_TEMPLATE/new-issue.md:3-4,11]().
- **`SECURITY.md`**: Provides the legal and procedural framework for responsible disclosure [SECURITY.md:1-13]().

Sources: [README.md:1-21](), [SECURITY.md:1-13](), [.github/ISSUE_TEMPLATE/new-issue.md:1-12]()

---

