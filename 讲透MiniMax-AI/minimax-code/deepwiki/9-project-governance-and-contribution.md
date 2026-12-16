<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 9 Project Governance and Contribution · fetched 2026-12-14 -->

# Project Governance and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-feature-request.yml](.github/ISSUE_TEMPLATE/02-feature-request.yml)
- [.github/ISSUE_TEMPLATE/03-question.yml](.github/ISSUE_TEMPLATE/03-question.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/workflows/label-issue-product.yml](.github/workflows/label-issue-product.yml)
- [docs/maintainers.md](docs/maintainers.md)

</details>



This section provides a high-level overview of project governance policies, contribution workflows, review ownership, licensing, and security frameworks for the MiniMax Code repository (`minimax-code`). It covers how contributions and issue triage are managed, how maintainers coordinate reviews, and where to find legal and security policies. For deep-dive workflows, templates, licensing specifics, and security reporting, please refer to the child pages.

---

## Contribution and Issue Triage Workflow

Contributions and issue tracking are carefully coordinated to maintain the stability and architectural integrity of the public projection of the internal monorepo (`CONTRIBUTING.md:1-8`, `docs/maintainers.md:1-18`). Issue intake relies on structured YAML templates in `.github/ISSUE_TEMPLATE/` (`.github/ISSUE_TEMPLATE/01-bug-report.yml:1-102`, `.github/ISSUE_TEMPLATE/02-feature-request.yml:1-50`, `.github/ISSUE_TEMPLATE/03-question.yml:1-45`, `.github/ISSUE_TEMPLATE/docs.yml:1-32`), paired with automated workflow processing via `.github/workflows/label-issue-product.yml:1-72`.

Key workflow practices include:
- **Collaborator-only code contributions:** Code and documentation contributions are accepted exclusively from recognized repository collaborators (`CONTRIBUTING.md:5-7`, `docs/maintainers.md:18-19`). External users can report issues, ask questions, and propose enhancements through GitHub issues (`docs/maintainers.md:18-19`).
- **Structured Issue Triage:** Issues are classified using standardized types (`bug`, `enhancement`, `documentation`, `question`) and product scopes (`desktop`, `cli`, `tui`) managed by maintainers and automation (`docs/maintainers.md:20-36`).
- **Local Validation:** Contributors run verification scripts such as `scripts/verify.mjs` to execute checks, tests, and source inventory validation prior to code review (`CONTRIBUTING.md:38-42`).

For detailed contribution workflows, templates, and agent rules, see [Contribution Workflow and Templates](#9.1).

Sources: `CONTRIBUTING.md:1-42`, `docs/maintainers.md:1-36`, `.github/ISSUE_TEMPLATE/01-bug-report.yml:1-102`, `.github/workflows/label-issue-product.yml:1-72`

Title: Issue Intake and Contribution Architecture
```mermaid
graph TD
  User["IssueOrPRSubmission"] --> Templates["IssueTemplates [.github/ISSUE_TEMPLATE/]"]
  Templates --> BugReport["BugReportTemplate [.github/ISSUE_TEMPLATE/01-bug-report.yml]"]
  Templates --> FeatureReq["FeatureRequestTemplate [.github/ISSUE_TEMPLATE/02-feature-request.yml]"]
  Templates --> QuestionTpl["QuestionTemplate [.github/ISSUE_TEMPLATE/03-question.yml]"]
  Templates --> DocsTpl["DocsTemplate [.github/ISSUE_TEMPLATE/docs.yml]"]
  User --> WorkflowAction["GitHubActionWorkflow [.github/workflows/label-issue-product.yml]"]
  WorkflowAction --> TriagePolicy["TriageGuidelines [docs/maintainers.md]"]
  TriagePolicy --> LocalVerify["LocalVerificationScript [scripts/verify.mjs]"]
```
Sources: `.github/ISSUE_TEMPLATE/01-bug-report.yml:1-102`, `.github/workflows/label-issue-product.yml:1-72`, `docs/maintainers.md:1-36`, `CONTRIBUTING.md:38-42`

---

## Project Roles and Review Ownership

Maintainers and designated reviewers enforce architectural boundaries, code quality, and security policies across the repository (`docs/maintainers.md:1-12`). Review routing is governed via `.github/CODEOWNERS`, and pull request validations follow standard checklists [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md)() (`CONTRIBUTING.md:11-14`). 

Maintainer responsibilities span repository administration, release coordination, code review, security triage, and shared-source synchronization (`docs/maintainers.md:3-12`). Every pull request requires independent review from someone other than the author (`docs/maintainers.md:8-12`).

For details on review ownership, issue triage states, and maintainer responsibilities, see [Contribution Workflow and Templates](#9.1).

Sources: `docs/maintainers.md:1-12`, `CONTRIBUTING.md:11-14`

---

## Licensing, Notices and Security Policy

The repository maintains strict compliance and legal transparency through dedicated root documents:
- **Licensing:** Project licensing terms are specified in `LICENSE` and accompanied by status documentation in `LICENSE-STATUS.md`, `NOTICE`, and `THIRD_PARTY_NOTICES` (`docs/release-audit.md:12-14`). These files document first-party boundaries and third-party dependencies within `third_party/`.
- **Security Policy:** Security vulnerabilities are handled via a private reporting policy managed through `SECURITY.md:1-20`. Contributors and users must adhere to responsible disclosure guidelines and report sensitive bugs privately rather than via public issues (`SECURITY.md:1-11`).

For exact licensing texts, status inventories, and security policies, see [Licensing, Notices and Security Policy](#9.2).

Sources: `docs/release-audit.md:12-14`, `LICENSE-STATUS.md:1-1`, `SECURITY.md:1-20`

Title: Governance, Licensing and Security Ecosystem
```mermaid
graph TD
  LicenseDoc["LicenseAndNoticeFiles [LICENSE]"] --> LegalCompliance["LegalComplianceModule"]
  StatusDoc["LicenseStatus [LICENSE-STATUS.md]"] --> LegalCompliance
  SecurityDoc["SecurityPolicy [SECURITY.md]"] --> SecurityReporting["PrivateSecurityReporting"]
  MaintainerDoc["MaintainerGuidelines [docs/maintainers.md]"] --> ReleaseCoord["ReleaseCoordination"]
  VerifyScript["VerificationScript [scripts/verify.mjs]"] --> LocalValidation["LocalVerification"]
  ReleaseCoord --> SecurityReporting
  ReleaseCoord --> LocalValidation
```
Sources: `SECURITY.md:1-20`, `docs/maintainers.md:1-60`, `scripts/verify.mjs`, `LICENSE-STATUS.md:1-1`

---

## Links to Child Pages

- **[Contribution Workflow and Templates](#9.1):** Detailed walkthrough of issue templates, pull request checklists, `CODEOWNERS` routing, `AGENTS.md` rules, `.agents/skills` workflows, and spec documents.
- **[Licensing, Notices and Security Policy](#9.2):** Comprehensive licensing texts, third-party attribution notices, security policies, open-source status, and branding assets.

---

Understanding these governance frameworks, contribution paths, and compliance requirements is essential for working safely and effectively within the MiniMax Code codebase.

Sources: `CONTRIBUTING.md:1-20`, `SECURITY.md:1-10`, `docs/maintainers.md:1-20`

---

