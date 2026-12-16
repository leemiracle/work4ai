<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-openclaw-skills · page 5 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the contribution process for adding skills to the Awesome OpenClaw Skills list. This repository operates strictly as a curated link aggregator for skills published on [ClawHub](https://clawhub.ai), OpenClaw's public skills registry [CONTRIBUTING.md:1-5](). Contributors cannot host skills directly in this repository; all submissions must link to an existing ClawHub listing [CONTRIBUTING.md:5]().

For deep technical details and comprehensive guidelines, refer to the following child pages:
- **Prerequisites and Requirements**: [Prerequisites and Requirements](#5.1)
- **Submission Process**: [Submission Process](#5.2)
- **Quality Standards**: [Quality Standards](#5.3)
- **Security Requirements**: [Security Requirements](#5.4)
- **Maintenance and Updates**: [Maintenance and Updates](#5.5)

## Contribution Model Overview

The contribution workflow establishes a clear boundary between upstream skill development on ClawHub and downstream curation in this repository. Skills must be fully baked, tested, and published before they can be added to the Awesome list.

Title: Contribution Lifecycle
```mermaid
flowchart TB
    Dev["Skill Developer"]
    OfficialRepo["openclaw/skills<br/>GitHub Repository"]
    ClawHub["ClawHub Registry<br/>clawhub.ai"]
    AwesomeRepo["awesome-openclaw-skills<br/>THIS repository"]
    
    Dev -->|"1. Publish skill"| OfficialRepo
    OfficialRepo -->|"2. Sync"| ClawHub
    ClawHub -->|"3. Community usage<br/>Real-world adoption"| Mature["Mature Skill<br/>Proven usage"]
    Mature -->|"4. Submit PR with link"| AwesomeRepo
    
    AwesomeRepo -->|"5. pr-check.yml"| Validation["Automated Link Check"]
    Validation -->|"6. Review process"| Review["Maintainer Review"]
    Review -->|"Meets criteria"| Merged["Merged to main<br/>Listed in README.md"]
```

Sources: [CONTRIBUTING.md:1-6](), [CONTRIBUTING.md:30-33](), [.github/workflows/pr-check.yml:1-35]()

---

## 5.1. Prerequisites and Requirements

Before submitting a skill, contributors must ensure their skill meets fundamental eligibility criteria. Skills must be published on ClawHub with passing tests, include documentation via `SKILL.md`, and demonstrate proven real-world community usage [CONTRIBUTING.md:24-30](). Brand-new skills and crypto/finance-related submissions are excluded [CONTRIBUTING.md:30-31]().

For complete eligibility rules, required formats, and category exclusions, see [Prerequisites and Requirements](#5.1).

Sources: [CONTRIBUTING.md:24-32]()

---

## 5.2. Submission Process

Submitting a skill involves updating `README.md` with a properly formatted markdown link, providing the required ClawHub URL in the pull request description, and passing automated validation checks [CONTRIBUTING.md:9-15](), [.github/workflows/pr-check.yml:11-35](). The automated workflow `.github/workflows/pr-check.yml` validates PR descriptions using regex patterns to ensure compliance [.github/workflows/pr-check.yml:17]().

Title: Automated PR Validation Logic
```mermaid
flowchart TD
    PR["PR Opened/Edited"] --> Trigger[".github/workflows/pr-check.yml"]
    Trigger --> Script["Check PR Body"]
    
    Script --> ClawHubCheck{"Contains<br/>clawhub.ai link?"}
    ClawHubCheck -- No --> Error1["Error: Missing ClawHub link"]
    
    Error1 --> Fail["Comment on PR & Set Failed"]
    
    ClawHubCheck -- Yes --> Pass["Check Passed"]
```

For step-by-step submission instructions and PR naming conventions, see [Submission Process](#5.2).

Sources: [CONTRIBUTING.md:9-41](), [.github/workflows/pr-check.yml:1-35]()

---

## 5.3. Quality Standards

To maintain a high signal-to-noise ratio in the Awesome list, submissions must adhere to strict quality benchmarks. Descriptions must be concise (10 words or fewer) [CONTRIBUTING.md:29](), duplicate skills are rejected [CONTRIBUTING.md:60](), and multi-skill authors should group entries cleanly [CONTRIBUTING.md:17-18]().

For details on documentation expectations, duplicate detection, and community adoption standards, see [Quality Standards](#5.3).

Sources: [CONTRIBUTING.md:17-18](), [CONTRIBUTING.md:28-30](), [CONTRIBUTING.md:60]()

---

## 5.4. Security Requirements

Security is paramount in the OpenClaw ecosystem. Only skills whose security status on ClawHub is clean and unflagged are accepted [CONTRIBUTING.md:27](), [CONTRIBUTING.md:49](). Suspicious or flagged skills are strictly barred from inclusion [CONTRIBUTING.md:49]().

For information on automated security checks, vulnerability scanning, and reporting suspicious entries, see [Security Requirements](#5.4).

Sources: [CONTRIBUTING.md:27](), [CONTRIBUTING.md:47-51]()

---

## 5.5. Maintenance and Updates

The catalog requires ongoing maintenance to ensure links remain valid and deprecated skills are promptly removed [CONTRIBUTING.md:44-45](). Contributors can assist by submitting pull requests to fix typos, update descriptions, or clean up broken references [CONTRIBUTING.md:44]().

For guidelines on updating entries, handling community issue reports, and deprecation policies, see [Maintenance and Updates](#5.5).

Sources: [CONTRIBUTING.md:42-46](), [CONTRIBUTING.md:58-60]()

---

