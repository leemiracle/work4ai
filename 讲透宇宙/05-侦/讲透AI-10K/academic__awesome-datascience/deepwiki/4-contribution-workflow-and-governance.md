<!-- source: DeepWiki mcp.deepwiki.com · repo academic/awesome-datascience · page 4 Contribution Workflow and Governance · fetched 2026-11-19 -->

# Contribution Workflow and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OWNERS](OWNERS)

</details>



This page provides a high-level overview of how contributions are proposed, formatted, reviewed, and merged into the Awesome Data Science repository, alongside the behavioral standards governing community interaction. It serves as a parent page, linking to more detailed child pages for specific aspects of the workflow and governance.

## Contribution Guidelines and Entry Format

All contributions to the repository must adhere to specific guidelines to ensure consistency and quality. These guidelines cover how resources should be sourced, the required format for entries, alphabetization rules, and standards for link hygiene. This includes preferring `https://` links, avoiding URL shorteners, and understanding how to handle links that might be ignored by the automated link checker.

For details on these rules, including the exact entry format `[Name](URL) - Short description.`, and criteria for review, see [Contribution Guidelines and Entry Format](#4.1).

*Sources: [CONTRIBUTING.md:1-32]()*

## Pull Request Template and Metadata Requirements

The repository utilizes a mandatory pull request (PR) template to standardize submissions and ensure all necessary information is provided. This template requires contributors to summarize their changes, declare their relationship to the project being submitted, and specify its license type. A unique aspect is the "Tip Requirement" for service or closed-source entries, which requests a small monthly or yearly tip to support maintenance.

### Pull Request Metadata Flow

```mermaid
graph TD
    A[Contributor] --> B{Create Pull Request};
    B --> C[PR Template];
    C --> D[Summary];
    C --> E[Tip Requirement];
    E -- "$1 monthly or $12 yearly" --> E1[Service or Closed Source];
    E -- "No tip" --> E2[Fully Open Source];
    C --> F[License Type];
    F -- "e.g., MIT, Apache-2.0" --> F1[License Details];
    C --> G[Relationship to Project];
    G -- "e.g., Owner, Contributor" --> G1[Role Definition];
    C --> H[Checklist];
    H -- "Read CONTRIBUTING.md" --> H1[Compliance];
    H -- "Verified links" --> H2[Link Hygiene];
    H -- "Information accurate" --> H3[Accuracy];
    H --> I[Submit PR];
```

*Sources: [.github/pull_request_template.md:1-63](), [CONTRIBUTING.md:45]()*

For a comprehensive breakdown of the PR template's mandatory fields, the tip requirement, license type enumeration, relationship taxonomy, and the final checklist, see [Pull Request Template and Metadata Requirements](#4.2).

*Sources: [.github/pull_request_template.md:1-63]()*

## Code Ownership and Code of Conduct

The repository's governance structure is defined by the `OWNERS` file, which specifies the individuals responsible for reviewing and approving contributions. This file ensures that changes are vetted by designated maintainers. Complementing this technical governance, the `CODE_OF_CONDUCT.md` file establishes behavioral standards for all participants, fostering an inclusive and respectful community environment.

### Governance and Behavioral Standards Integration

```mermaid
graph TD
    A[Contribution Submitted] --> B{Pull Request};
    B --> C[Reviewers Defined in OWNERS];
    C -- "Review Feedback" --> B;
    C -- "Approval" --> D[Approvers Defined in OWNERS];
    D --> E[Merge to Main Branch];
    
    F[Community Interaction] --> G{CODE_OF_CONDUCT.md};
    G -- "Behavioral Standards" --> F;
    G -- "Enforcement" --> H[Project Team];
    H -- "Incident Reporting" --> I[hi@academic.io];
    
    B -- "Adherence to Standards" --> G;
    F -- "Respectful Engagement" --> G;
```

*Sources: [OWNERS:1-6](), [CODE_OF_CONDUCT.md:1-66]()*

For detailed information on the `OWNERS` file configuration, including reviewer and approver roles, and the behavioral standards outlined in `CODE_OF_CONDUCT.md`, see [Code Ownership and Code of Conduct](#4.3).

*Sources: [OWNERS:1-6](), [CODE_OF_CONDUCT.md:1-66]()*

---

