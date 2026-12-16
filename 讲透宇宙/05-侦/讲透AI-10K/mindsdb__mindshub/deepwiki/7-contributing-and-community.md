<!-- source: DeepWiki mcp.deepwiki.com · repo mindsdb/mindshub · page 7 Contributing and Community · fetched 2026-11-19 -->

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the framework for participating in the MindsHub ecosystem. As an open-source project, MindsHub relies on a structured process for code contributions, bug reporting, and community engagement to ensure the stability and security of the platform.

MindsHub follows a standard open-source governance model, utilizing GitHub for issue tracking, code reviews, and community discussions. Contributors are expected to adhere to specific legal requirements (CLAs) and behavioral standards (Code of Conduct) to maintain a collaborative and professional environment.

## Contribution Channels

There are several ways to engage with the project, ranging from technical implementation to community support:

*   **Bug Reporting:** Identifying and documenting issues in the platform.
*   **Feature Proposals:** Suggesting new functionalities or enhancements.
*   **Documentation:** Improving the clarity and coverage of technical guides.
*   **Code Implementation:** Submitting bug fixes or new features via Pull Requests.
*   **Testing:** Validating new releases and edge cases.
*   **Community Support:** Assisting other users in [GitHub Discussions](https://github.com/mindsdb/mindsdb/discussions) or the [Slack community](https://mindsdb.com/joincommunity).

**Sources:**
- [CONTRIBUTING.md:7-15]()
- [CONTRIBUTING.md:36-42]()

## Contribution Lifecycle

The project utilizes a "fork-and-pull" Git workflow to manage changes. This ensures that every contribution is reviewed by maintainers and passes automated quality gates before being merged into the `main` branch.

### The Fork-and-Pull Process
The following diagram maps the logical contribution steps to the specific requirements defined in the repository's templates.

**Contribution Flow to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify Issue/Feature"]
        B["Develop Change"]
        C["Submit PR"]
        D["Code Review"]
    end

    subgraph "Code Entity Space"
        A1["Issue Templates (.github/ISSUE_TEMPLATE/)"]
        B1["PEP 8 Guidelines"]
        C1[".github/pull_request_template.md"]
        D1["CODEOWNERS"]
        E1["CodeQL Security Workflow"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    C1 --> E1
```

For a detailed walkthrough of the technical requirements for PRs, including the PEP 8 checklist and verification steps, see **[Contribution Workflow (#7.1)](#)**.

**Sources:**
- [CONTRIBUTING.md:16-27]()
- [.github/pull_request_template.md:1-36]()

## Legal and Community Standards

To protect both the contributors and the project, MindsHub implements a formal legal framework and a code of conduct. 

### Legal Framework (CLA)
All contributors must sign a Contributor License Agreement (CLA). This process is managed via an automated bot that tracks signatures in a `cla.json` ledger. When a PR is opened, the system checks if the contributor has commented to sign the agreement; otherwise, the PR cannot be merged.

### Community Standards
The project is governed by a **Code of Conduct** that defines expected behavior and a **Security Policy** for disclosing vulnerabilities. Contributors are expected to follow these standards in all interactions, whether on GitHub, Slack, or other community forums.

**Community Governance Structure**

```mermaid
graph LR
    subgraph "Governance Entities"
        CLA["cla.json (Ledger)"]
        COC["CODE_OF_CONDUCT.md"]
        SEC["SECURITY.md"]
    end

    subgraph "Workflow Integration"
        PR["Pull Request"]
        BOT["CLA Bot"]
        CHECK["Verification Check"]
    end

    PR --> BOT
    BOT -- "Checks" --> CLA
    PR -- "Must Comply" --> COC
    PR -- "Security Audit" --> SEC
    BOT -- "Updates" --> CHECK
```

For details on the CLA signing process, the individual vs. entity agreements, and security disclosure procedures, see **[CLA, Code of Conduct, and Security Policy (#7.2)](#)**.

**Sources:**
- [CONTRIBUTING.md:44-46]()
- [.github/pull_request_template.md:29-33]()

---

