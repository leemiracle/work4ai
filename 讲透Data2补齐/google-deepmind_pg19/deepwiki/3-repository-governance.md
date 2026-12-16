<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/pg19 · page 3 Repository Governance · fetched 2026-11-22 -->

# Repository Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



The repository governance framework defines the legal terms, licensing permissions, and community contribution policies for the PG-19 benchmark suite. This page serves as a high-level parent guide to the repository's legal constraints and maintenance posture. For complete details, consult the child pages on licensing and contribution guidelines.

## 3.1 Licensing (Apache 2.0)

The PG-19 repository is licensed under the Apache License, Version 2.0 [LICENSE:2-4]. This permissive open-source license governs the use, reproduction, and distribution of the repository's code, documentation, and associated assets. Under these terms, users are granted a perpetual, worldwide, non-exclusive, royalty-free copyright and patent license to modify and distribute the work, provided that appropriate copyright notices, attribution notices, and a copy of the license are included [LICENSE:67-123].

For detailed information regarding redistribution obligations, liability limitations, and specific attribution requirements, see [Licensing (Apache 2.0)](#3.1).

### Governance Entity Mapping

```mermaid
graph TD
    LegalFramework["LegalFramework"] --> ApacheLicense["ApacheLicense20"]
    ApacheLicense --> LicenseFile["LICENSE"]
    LicenseFile --> TermsAndConditions["TERMS_AND_CONDITIONS"]
    
    sub5["CodeEntitySpace"]
    LicenseFile -.-> sub5
```
Sources: [LICENSE:2-126]()

---

## 3.2 Contributions and Contact

The repository maintains a strict maintenance posture regarding external code and data modifications. As documented in the contribution policy, the repository does not currently accept external contributions [CONTRIBUTING.md:1-1]. This policy ensures the stability and reproducibility of the PG-19 benchmark dataset across research evaluations.

For information on how to reach maintainers, report issues, or handle dataset metadata inquiries, see [Contributions and Contact](#3.2).

### Contribution Enforcement Flow

```mermaid
graph TD
    Developer["ExternalDeveloper"] --> AttemptContribution["SubmitPullRequest"]
    AttemptContribution --> PolicyCheck["CheckContributingPolicy"]
    PolicyCheck --> Reject["RejectContribution"]
    Reject --> PolicyFile["CONTRIBUTING.md"]
    
    sub6["CodeEntitySpace"]
    PolicyFile -.-> sub6
```
Sources: [CONTRIBUTING.md:1-1]()

---

