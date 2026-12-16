<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · page 5 Contributing Guide · fetched 2026-11-19 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



The **Awesome GPT Image 2** repository is a community-driven library. We rely on contributions from prompt engineers and AI enthusiasts to maintain a high-quality collection of visual generation patterns. This guide provides a high-level overview of how you can contribute new prompts or report issues with existing content.

To ensure quality control and automated synchronization with our backend CMS, we exclusively use **GitHub Issues** as the entry point for all contributions [docs/CONTRIBUTING.md:15-18]().

### Contribution Overview

The following diagram illustrates the relationship between the community submission process and the underlying code entities that handle the data.

**Community to Code Entity Mapping**
```mermaid
graph TD
    User["Community Contributor"] -- "Fills" --> IssueTemplate["submit-prompt.yml"]
    IssueTemplate -- "Creates" --> GHIssue["GitHub Issue (prompt-submission)"]
    Maintainer["Maintainer"] -- "Reviews & Labels" --> GHIssue
    GHIssue -- "Triggers" --> SyncScript["sync-approved-to-cms.ts"]
    SyncScript -- "Parses" --> FieldMap["FIELD_NAME_MAP"]
    SyncScript -- "Uploads to" --> PayloadCMS["Payload CMS"]
```
Sources: [.github/ISSUE_TEMPLATE/submit-prompt.yml:1-5](), [docs/CONTRIBUTING.md:83-90]()

---

## Prompt Submission Workflow

The submission process is designed to be low-friction for users while providing structured data for our automation pipeline. Contributors use a specific issue template that captures metadata such as the prompt text, author attribution, and result images.

Once an issue is submitted, it undergoes a manual review by the maintenance team. The transition from a "Natural Language" submission to a "Code-Ready" asset is triggered by the application of the `approved` label.

*   **SLA**: Submissions are typically reviewed within 48 hours [docs/CONTRIBUTING.md:22-22]().
*   **Automation**: Approved prompts are synced to the CMS and will appear in the localized README files within a 4-hour window [docs/CONTRIBUTING.md:23-24]().

For a detailed step-by-step guide on the submission fields and the lifecycle of a prompt, see **[Prompt Submission Workflow](#5.1)**.

Sources: [docs/CONTRIBUTING.md:19-25](), [.github/ISSUE_TEMPLATE/submit-prompt.yml:22-120]()

---

## Quality Standards and Licensing

To maintain the reputation of the library as a "pixel-perfect" resource, we enforce strict quality standards. We look for prompts that demonstrate the unique capabilities of GPT Image 2, such as complex layouts, text rendering, and consistent character styles.

### Content Lifecycle Diagram

This diagram shows how content moves through the system's quality gates.

**Content Validation Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
    A["Submission"] --> B{"Quality Check"}
    B -- "Reject" --> C["Closed Issue"]
    B -- "Approve" --> D["'approved' Label"]
    end

    subgraph "Code & Data Space"
    D --> E["sync-approved-to-cms.ts"]
    E --> F["CMS Prompt Record"]
    F --> G["generate-readme.ts"]
    G --> H["README_*.md"]
    end
```
Sources: [docs/CONTRIBUTING.md:83-90](), [docs/CONTRIBUTING.md:57-74]()

### Key Requirements
*   **Licensing**: All contributions are licensed under **CC BY 4.0** [docs/CONTRIBUTING.md:79-79]().
*   **Media**: Images must be high-resolution (min 512px) and free of watermarks [docs/CONTRIBUTING.md:44-51]().
*   **Safety**: We strictly prohibit NSFW or harmful content [docs/CONTRIBUTING.md:71-72]().

For detailed acceptance criteria and the copyright takedown process, see **[Quality Standards and Licensing](#5.2)**.

Sources: [docs/CONTRIBUTING.md:44-82](), [.github/ISSUE_TEMPLATE/submit-prompt.yml:120-130]()

---

## Reporting Bugs and Feedback

If you encounter issues with the repository scripts, broken links in the README, or incorrect prompt translations, please use the **Bug Report** template.

*   **Bug Reports**: Used for technical issues with the automation pipeline or repository structure [.github/ISSUE_TEMPLATE/bug-report.yml:1-4]().
*   **Copyright Takedowns**: If you believe content infringes on your intellectual property, please open a Bug Report issue for immediate review [.github/ISSUE_TEMPLATE/submit-prompt.yml:13-15]().

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-58](), [docs/CONTRIBUTING.md:95-95]()

---

