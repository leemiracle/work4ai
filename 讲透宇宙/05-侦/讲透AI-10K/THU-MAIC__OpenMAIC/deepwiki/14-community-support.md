<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 14 Community & Support · fetched 2026-11-19 -->

# Community & Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [app/api/pbl/v3/packages/route.ts](app/api/pbl/v3/packages/route.ts)
- [lib/pbl/v3/README.md](lib/pbl/v3/README.md)
- [lib/server/pbl-v3/runtime.ts](lib/server/pbl-v3/runtime.ts)
- [lib/server/sandbox/README.md](lib/server/sandbox/README.md)
- [lib/server/sandbox/service.ts](lib/server/sandbox/service.ts)
- [package.json](package.json)
- [tests/pbl/v3/application.test.ts](tests/pbl/v3/application.test.ts)
- [tests/pbl/v3/endpoint-gates.test.ts](tests/pbl/v3/endpoint-gates.test.ts)

</details>



This page provides information about getting help with OpenMAIC, connecting with the community, reporting issues, security disclosures, and contributing to the project. It details the technical workflows for contributors, issue templates, security reporting policies, and the support channels available for users and developers.

---

## Community Channels

OpenMAIC maintains active communities for real-time discussion, localized support, and architectural design across multiple platforms.

- **Discord Community:** The primary international community channel for real-time technical support, feature discussions, and sharing classroom examples (`[https://discord.gg/p8Pf2r3SaG](https://discord.gg/p8Pf2r3SaG)`) [README.md:27-28](), [README-zh.md:27-28]().
- **Feishu (Lark) Community:** A dedicated group for the Chinese-speaking community providing synchronized updates and localized support [README.md:29-30](), [README-zh.md:29-30]().
- **GitHub Discussions:** Utilized for architectural changes, major feature proposals, and UI design reviews before pull requests are opened [CONTRIBUTING.md:11-13]().

Sources: [README.md:27-30](), [README-zh.md:27-30](), [CONTRIBUTING.md:11-13]()

---

## Contributing to OpenMAIC

We welcome contributions ranging from bug fixes to new feature implementations. The project follows a strict contribution workflow and code quality framework defined in `CONTRIBUTING.md`.

### Contribution Types & Procedures

| Contribution Type | Action / Requirement |
| :--- | :--- |
| **Bug fix** | Open a PR directly (must link an issue) [CONTRIBUTING.md:9-9]() |
| **Extending existing features** | Open a PR directly (e.g., adding a model provider, TTS engine) [CONTRIBUTING.md:10-10]() |
| **New feature / Architecture change** | Start a GitHub Discussion or ask in Discord **before** opening a PR [CONTRIBUTING.md:11-11]() |
| **Design / UI change** | Discuss in GitHub Discussion or Discord first with mockups [CONTRIBUTING.md:12-12]() |
| **Refactor-only PR** | Not accepted unless explicitly requested by a maintainer [CONTRIBUTING.md:13-13]() |
| **Documentation** | Open a PR directly [CONTRIBUTING.md:14-14]() |

### Claiming Issues
To avoid duplicate effort, contributors must comment on an issue to claim it before starting work [CONTRIBUTING.md:17-19](). If no meaningful update or WIP commit appears within 1 day, the issue may be reassigned [CONTRIBUTING.md:21-21]().

### Local Development Setup
Prerequisites include Node.js `>=22.19.0`, `pnpm`, and Docker for local PostgreSQL [CONTRIBUTING.md:25-30]().

```bash
# Clone the repository
git clone https://github.com/THU-MAIC/OpenMAIC.git
cd OpenMAIC

# Install dependencies and build workspace packages
pnpm install

# Configure environment variables
cp .env.example .env.local

# Start local PostgreSQL instance
pnpm db:up

# Start local development server
pnpm dev
```
Sources: [CONTRIBUTING.md:32-55](), [package.json:6-18]()

Sources: [CONTRIBUTING.md:7-55](), [package.json:6-18]()

---

## Reporting Issues & Security Disclosures

Issues and security vulnerabilities are tracked and triaged through dedicated channels. Public disclosure of security flaws is strictly discouraged.

### Bug Reports & Feature Requests
- **Bug Reports:** Use `.github/ISSUE_TEMPLATE/bug_report.yml` to specify steps to reproduce, deployment methods (Local, Docker, Vercel), browser, OS, version, and logs [.github/ISSUE_TEMPLATE/bug_report.yml:1-61]().
- **Feature Requests:** Use `.github/ISSUE_TEMPLATE/feature_request.yml` to describe the user problem, proposed solution, acceptance criteria, and affected project area [.github/ISSUE_TEMPLATE/feature_request.yml:1-68]().

### Security Reporting
If you discover a security vulnerability, do not open a public GitHub issue [SECURITY.md:17-18](). Report it privately via GitHub Private Vulnerability Reporting under the repository Security tab [SECURITY.md:19-21]().

Key deployment assumptions documented in `SECURITY.md` include:
- `ACCESS_CODE` is a shared site password, not user authentication [SECURITY.md:40-41]().
- The render service provides an isolation boundary only when configured with container egress lockdown (`RENDER_EGRESS_LOCKDOWN=true`) [SECURITY.md:42-42]().
- Forwarding headers are trusted only when `TRUST_PROXY_HEADERS=true` [SECURITY.md:43-43]().

Sources: [SECURITY.md:1-47](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-61](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-68]()

---

## Technical Support & Implementation Mapping

### Support Request Data Flow
This diagram maps support request ingestion pathways to codebase components and packages.

Title: "Support Request Data Flow"
```mermaid
graph TD
    "UserInput"["User Support Request"] -- "Bug/Feature Report" --> "GHIssues"["GitHub Issues Tracker"]
    
    subgraph "CodebaseEntitySpace"
        "GHIssues" -- "UI Components" --> "ComponentsComp"["app/ and components/"]
        "GHIssues" -- "API Routes" --> "AppRouterComp"["app/api/"]
        "GHIssues" -- "Core Logic" --> "LibComp"["lib/"]
        "GHIssues" -- "Workflows" --> "GithubActionsComp"[".github/workflows/"]
        "GHIssues" -- "Packages" --> "PackagesComp"["packages/"]
    end

    "UserInput" -- "Quick Question" --> "DiscordChan"["Discord Community Server"]
    "DiscordChan" -- "Knowledge Base" --> "WikiDocs"["Wiki & Documentation"]

    style "GHIssues" stroke-dasharray: 5 5
```
Sources: [CONTRIBUTING.md:7-15](), [.github/ISSUE_TEMPLATE/config.yml:1-8]()

### Contribution Verification Workflow
This diagram illustrates the verification commands and CI checks executed during pull request review.

Title: "Contribution Verification Workflow"
```mermaid
graph TD
    "DevChange"["Developer Workspace Changes"] --> "LocalChecks"["Local Verification"]
    
    subgraph "LocalVerificationLogic"
        "LocalChecks" --> "FormatCheck"["pnpm format"]
        "LocalChecks" --> "LintCheck"["pnpm lint --fix"]
        "LocalChecks" --> "TypesCheck"["npx tsc --noEmit"]
        "LocalChecks" --> "TestsCheck"["pnpm test"]
    end

    "LocalChecks" --> "PRSubmission"["Pull Request Submission"]
    
    subgraph "CIValidation"
        "PRSubmission" --> "CIWorkflow"["GitHub Actions workflow"]
        "CIWorkflow" --> "VersionCheck"["scripts/check-package-version-bumps.mjs"]
        "CIWorkflow" --> "NodeEngineCheck"["scripts/check-node-engine-contract.mjs"]
        "CIWorkflow" --> "I18nCheck"["scripts/check-i18n-keys.mjs"]
    end

    "CIValidation" -- "Pass" --> "MaintainerReview"["Maintainer Review & Merge"]
```
Sources: [package.json:20-30](), [CONTRIBUTING.md:87-110]()

---

## Licensing

OpenMAIC is licensed under the **MIT License** [README.md:21-21](), [package.json:5-5](). Contributions submitted to the repository are licensed under the same MIT terms.

Sources: [README.md:21-21](), [package.json:5-5]()

---

