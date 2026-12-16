<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 10 Contributing and License · fetched 2026-11-24 -->

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page documents the contribution guidelines and licensing terms for the Noisy Student Training repository. It covers the requirements for submitting code contributions, the review process, and the legal framework under which the code is distributed and can be used.

For information about setting up the development environment and running experiments, see [Getting Started](#2). For technical details about the codebase architecture, see [Core Components](#6).

---

## Contribution Process Overview

The repository follows Google's standard open-source contribution model, requiring a Contributor License Agreement (CLA) and peer review for all submissions.

### Contribution Workflow

```mermaid
graph TD
    START["Contributor"] --> CLA_CHECK{"CLA Signed?"}
    CLA_CHECK -->|"No"| SIGN_CLA["Sign CLA at<br/>cla.developers.google.com"]
    CLA_CHECK -->|"Yes"| FORK["Fork Repository"]
    SIGN_CLA --> FORK
    
    FORK --> DEVELOP["Make Changes<br/>in Feature Branch"]
    DEVELOP --> TEST["Test Changes<br/>(local validation)"]
    TEST --> PR["Submit Pull Request<br/>via GitHub"]
    
    PR --> REVIEW["Code Review<br/>(project maintainers)"]
    REVIEW --> CHANGES{"Changes<br/>Requested?"}
    CHANGES -->|"Yes"| DEVELOP
    CHANGES -->|"No"| GUIDELINES{"Follows Community<br/>Guidelines?"}
    
    GUIDELINES -->|"No"| REJECT["Request Rejected"]
    GUIDELINES -->|"Yes"| MERGE["Pull Request Merged"]
    
    MERGE --> END["Contribution Complete"]
```

**Sources:** [CONTRIBUTING.md:1-29]()

---

## Contributor License Agreement

All contributions to this project must be accompanied by a Contributor License Agreement (CLA). The CLA is a legal document that establishes the terms under which contributions are accepted.

### CLA Requirements

| Aspect | Details |
|--------|---------|
| **Purpose** | Grants the project permission to use and redistribute contributions |
| **Copyright Retention** | Contributors (or their employers) retain copyright to their contributions |
| **Submission URL** | https://cla.developers.google.com/ |
| **Frequency** | Generally only needs to be submitted once per Google account |
| **Reuse** | A CLA signed for one Google project applies to other Google projects |

The CLA does not transfer copyright ownership. Contributors maintain full ownership of their work while granting the project necessary permissions to incorporate and distribute the contribution as part of the larger codebase.

### CLA Status Verification

Contributors can verify their current CLA status by visiting the CLA portal at https://cla.developers.google.com/. This is particularly useful for contributors who have previously signed CLAs for other Google open-source projects.

**Sources:** [CONTRIBUTING.md:6-16]()

---

## Code Review Process

All submissions, including those from project maintainers, require peer review before being merged into the repository.

### Review Mechanism

```mermaid
graph LR
    subgraph "Submission Phase"
        CONTRIBUTOR["Contributor<br/>(Individual/Organization)"] --> PR_SUBMIT["Pull Request<br/>Submitted on GitHub"]
    end
    
    subgraph "Review Phase"
        PR_SUBMIT --> REVIEWER["Project Maintainers<br/>(Code Reviewers)"]
        REVIEWER --> FEEDBACK["Review Feedback"]
        FEEDBACK --> ITERATE{"Requires<br/>Changes?"}
    end
    
    subgraph "Resolution Phase"
        ITERATE -->|"Yes"| REVISIONS["Contributor<br/>Makes Revisions"]
        REVISIONS --> REVIEWER
        ITERATE -->|"No"| APPROVAL["Pull Request<br/>Approved"]
        APPROVAL --> MERGE["Merged into<br/>Main Branch"]
    end
```

### GitHub Pull Request Requirements

The repository uses GitHub's pull request system for code review. Contributors should:

1. **Create a fork** of the repository under their GitHub account
2. **Make changes** in a feature branch, not directly on the main branch
3. **Submit a pull request** from the feature branch to the main repository
4. **Respond to review feedback** by updating the pull request with additional commits
5. **Wait for approval** from project maintainers before the pull request is merged

For detailed information on using GitHub pull requests, contributors can consult the [GitHub Help documentation on pull requests](https://help.github.com/articles/about-pull-requests/).

**Sources:** [CONTRIBUTING.md:18-23]()

---

## Community Guidelines

This project adheres to [Google's Open Source Community Guidelines](https://opensource.google.com/conduct/), which establish standards for respectful and productive collaboration.

### Key Principles

The community guidelines emphasize:

- **Respectful communication** in all project interactions
- **Constructive feedback** during code reviews and discussions
- **Inclusive environment** welcoming contributors of all backgrounds and experience levels
- **Professional conduct** in issue tracking, pull requests, and other project forums

Violations of the community guidelines may result in contribution rejection or removal of access to project resources.

**Sources:** [CONTRIBUTING.md:26-28]()

---

## License Information

The repository is distributed under the Apache License, Version 2.0. This is a permissive open-source license that allows for broad usage while providing legal protections for both contributors and users.

### License Overview

| License Aspect | Details |
|----------------|---------|
| **License Type** | Apache License, Version 2.0 |
| **Effective Date** | January 2004 |
| **License URL** | http://www.apache.org/licenses/ |
| **Full Text Location** | [LICENSE:1-203]() in repository root |

### License Structure

```mermaid
graph TD
    LICENSE["Apache License 2.0"] --> DEFINITIONS["Section 1: Definitions<br/>(License, Licensor, Work,<br/>Contribution, Contributor)"]
    LICENSE --> COPYRIGHT["Section 2: Copyright License<br/>(Reproduce, Distribute,<br/>Derivative Works)"]
    LICENSE --> PATENT["Section 3: Patent License<br/>(Make, Use, Sell, Import)"]
    LICENSE --> REDISTRIBUTION["Section 4: Redistribution<br/>(Requirements for Distribution)"]
    LICENSE --> SUBMISSION["Section 5: Contribution Submission<br/>(Terms for Contributors)"]
    LICENSE --> TRADEMARKS["Section 6: Trademarks<br/>(No Trademark Rights)"]
    LICENSE --> WARRANTY["Section 7: Warranty Disclaimer<br/>(AS IS Basis)"]
    LICENSE --> LIABILITY["Section 8: Limitation of Liability<br/>(Damage Limitations)"]
    LICENSE --> ACCEPTING["Section 9: Additional Liability<br/>(Optional Obligations)"]
```

**Sources:** [LICENSE:1-177]()

---

## Copyright and Patent Grants

The Apache License 2.0 provides two primary grants to users and contributors.

### Copyright License Grant

Under [LICENSE:67-72](), contributors grant users:

- **Perpetual, worldwide license** to reproduce the work
- **Non-exclusive, no-charge, royalty-free** terms
- **Irrevocable** rights (cannot be taken back)
- **Rights to prepare derivative works** based on the original
- **Rights to publicly display and perform** the work
- **Rights to sublicense and distribute** in source or object form

### Patent License Grant

Under [LICENSE:74-88](), contributors grant users:

- **Patent license** for claims necessarily infringed by their contributions
- **Termination clause** if users initiate patent litigation against the work
- **Protection** for users implementing the work as documented

This dual-grant structure ensures that both copyright and patent rights are addressed, providing comprehensive legal clarity for users of the codebase.

**Sources:** [LICENSE:67-88]()

---

## Redistribution Requirements

Users redistributing the work or derivative works must comply with specific requirements outlined in [LICENSE:90-129]().

### Redistribution Checklist

```mermaid
graph TD
    REDISTRIBUTE["Redistributing Work<br/>or Derivative Works"] --> LICENSE_COPY["Include Copy of<br/>Apache License 2.0"]
    REDISTRIBUTE --> MODIFIED["Mark Modified Files<br/>with Change Notices"]
    REDISTRIBUTE --> NOTICES["Retain Copyright,<br/>Patent, Trademark Notices"]
    REDISTRIBUTE --> NOTICE_FILE{"Work Includes<br/>NOTICE File?"}
    
    NOTICE_FILE -->|"Yes"| INCLUDE_NOTICE["Include Readable Copy<br/>of NOTICE Attributions"]
    NOTICE_FILE -->|"No"| OPTIONAL["Optional: Add Own<br/>Copyright Statement"]
    
    INCLUDE_NOTICE --> PLACEMENT["Place in NOTICE File,<br/>Source Documentation,<br/>or Generated Display"]
    PLACEMENT --> OPTIONAL
    
    OPTIONAL --> COMPLIANCE["Complies with<br/>Redistribution Terms"]
```

### Required Actions

When redistributing the code or modified versions:

1. **Provide the license**: Recipients must receive a copy of the Apache License 2.0
2. **Mark modifications**: Modified files must carry prominent notices indicating changes
3. **Preserve attribution**: All copyright, patent, trademark, and attribution notices from the source must be retained
4. **Include NOTICE file**: If present, the NOTICE file attributions must be included in derivative works

### Optional Actions

Contributors may optionally:

- Add their own copyright statements to modifications
- Provide additional or different license terms for their modifications
- Offer warranty, support, or indemnity (at their own responsibility)

**Sources:** [LICENSE:90-129]()

---

## Contribution Submission Terms

The license explicitly addresses how contributions are handled when submitted to the project.

### Default Submission Terms

Under [LICENSE:131-137](), any contribution intentionally submitted for inclusion in the work is automatically subject to the Apache License 2.0 terms, unless the contributor explicitly states otherwise. This means:

- **No separate agreement needed** for most contributions after CLA is signed
- **Consistent licensing** across all contributions
- **Clear legal status** for contributed code

### Superseding Agreements

The section notes that separate license agreements between contributors and the project maintainers (Licensor) take precedence over these default terms if such agreements exist.

**Sources:** [LICENSE:131-137]()

---

## Warranty and Liability Disclaimers

The Apache License 2.0 includes important disclaimers that protect both contributors and users.

### Warranty Disclaimer

```mermaid
graph LR
    WORK["Work Provided<br/>(Software Code)"] --> BASIS["AS IS Basis"]
    BASIS --> NO_WARRANTIES["No Warranties<br/>or Conditions"]
    
    NO_WARRANTIES --> EXPRESS["No Express<br/>Warranties"]
    NO_WARRANTIES --> IMPLIED["No Implied<br/>Warranties"]
    
    IMPLIED --> TITLE["No Warranty<br/>of Title"]
    IMPLIED --> NON_INFRINGEMENT["No Warranty of<br/>Non-Infringement"]
    IMPLIED --> MERCHANTABILITY["No Warranty of<br/>Merchantability"]
    IMPLIED --> FITNESS["No Warranty of<br/>Fitness for Purpose"]
    
    BASIS --> RESPONSIBILITY["User Responsible for<br/>Determining Appropriateness"]
```

Under [LICENSE:144-152](), the work is provided "AS IS" with:

- **No warranties of any kind** (express or implied)
- **No guarantee of title** (ownership clarity)
- **No guarantee of non-infringement** (patent/copyright issues)
- **No guarantee of merchantability** (fitness for sale)
- **No guarantee of fitness** for any particular purpose

Users are **solely responsible** for determining whether the work is appropriate for their use case and assume all risks associated with using or redistributing it.

### Liability Limitation

Under [LICENSE:154-164](), contributors cannot be held liable for:

- **Direct, indirect, special, or incidental damages**
- **Consequential damages** of any kind
- **Loss of goodwill, work stoppage, or computer failure**
- **Any commercial damages or losses**

This protection applies even if the contributor has been advised that such damages are possible. The limitation applies under all legal theories (tort, contract, or otherwise), except in cases of deliberate and grossly negligent acts or as required by applicable law.

**Sources:** [LICENSE:144-164]()

---

## Trademark Restrictions

The Apache License 2.0 explicitly does **not** grant permission to use trade names, trademarks, service marks, or product names of the licensor, except for reasonable and customary use in describing the origin of the work.

This means users can:

- **State the origin** of the code (e.g., "Based on Noisy Student Training from Google Research")
- **Reproduce the NOTICE file** content as required

But users cannot:

- **Use Google trademarks** for their own products or services
- **Imply endorsement** by Google or the original authors
- **Use project names** as their own product names without permission

**Sources:** [LICENSE:139-142]()

---

## Summary Table: Key Legal Terms

| Term | Definition | Implication |
|------|------------|-------------|
| **License** | Apache License 2.0 terms ([LICENSE:10-11]()) | Governs all use, reproduction, and distribution |
| **Licensor** | Copyright owner granting the license ([LICENSE:13-14]()) | Google Research (for this repository) |
| **Work** | Software made available under the license ([LICENSE:36-39]()) | The Noisy Student Training codebase |
| **Contribution** | Authorship submitted for inclusion ([LICENSE:49-61]()) | Pull requests, bug fixes, enhancements |
| **Contributor** | Entity making contributions ([LICENSE:63-65]()) | Individuals or organizations with merged PRs |
| **Source Form** | Preferred form for modifications ([LICENSE:27-29]()) | Python source code, shell scripts |
| **Object Form** | Compiled or transformed form ([LICENSE:31-34]()) | Bytecode, Docker images, model checkpoints |
| **Derivative Works** | Works based on the original ([LICENSE:41-47]()) | Modified versions, extended implementations |

**Sources:** [LICENSE:8-65]()

---

## Practical Implications for Users

### For Users of the Code

Users who want to utilize the Noisy Student Training codebase can:

- **Download and use** the code for any purpose (commercial or non-commercial)
- **Modify the code** to suit their specific needs
- **Create derivative works** based on the implementation
- **Redistribute** original or modified versions, subject to redistribution requirements

Users must:

- **Include the Apache License 2.0** with any distributions
- **Retain all copyright and attribution notices**
- **Mark modified files** with change notices
- **Accept the code "AS IS"** without warranty

### For Contributors

Contributors who want to improve the codebase must:

- **Sign the CLA** at https://cla.developers.google.com/
- **Submit pull requests** via GitHub for review
- **Follow community guidelines** during all interactions
- **Accept Apache License 2.0 terms** for their contributions

Contributors retain:

- **Copyright to their contributions**
- **Ability to use their code** in other projects
- **Credit** through Git commit history and attribution notices

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:67-137]()

---

## Contact and Resources

For questions or issues related to contributions or licensing:

- **CLA Issues**: Visit https://cla.developers.google.com/
- **Pull Request Help**: See [GitHub Help](https://help.github.com/articles/about-pull-requests/)
- **Community Guidelines**: Review [Google's Open Source Community Guidelines](https://opensource.google.com/conduct/)
- **License Text**: Full text available in [LICENSE:1-203]()

**Sources:** [CONTRIBUTING.md:1-29]()