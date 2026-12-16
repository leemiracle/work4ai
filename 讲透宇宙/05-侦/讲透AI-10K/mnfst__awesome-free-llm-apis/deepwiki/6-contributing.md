<!-- source: DeepWiki mcp.deepwiki.com · repo mnfst/awesome-free-llm-apis · page 6 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)
- [license](license)

</details>



This page outlines the guidelines and processes for contributing to the `awesome-free-llm-apis` repository. Your contributions help maintain a comprehensive and up-to-date catalog of free-tier LLM APIs. This repository operates under the [CC0 1.0 Universal license](license:3-4) which means all contributions are dedicated to the public domain.

The core principle of this repository is that `README.md` is automatically generated from `data.json` [contributing.md:6-7] by a CI process. Therefore, all contributions related to provider information must be made by modifying `data.json`.

## Contribution Workflow Overview

The contribution process involves proposing changes to the `data.json` file through a Pull Request (PR). These changes are then reviewed against specific inclusion criteria before being merged.

### Contribution Workflow
```mermaid
graph TD
    A["Start: Identify a Free LLM API"] --> B["Review Inclusion Criteria"];
    B -- "Meets Criteria?" --> C{{"No: Stop"}};
    B -- "Meets Criteria?" --> D["Yes: Prepare data.json Entry"];
    D --> E["Create Pull Request (PR)"];
    E --> F["Provide Evidence (Docs Link)"];
    F --> G["Review and Verification"];
    G -- "Changes Requested?" --> D;
    G -- "Approved" --> H["Merge PR"];
    H --> I["CI Generates README.md"];
    I --> J["End: README.md Updated"];
```
Sources: [contributing.md:10-19]()

## Inclusion Criteria

To ensure the quality and relevance of the listed APIs, specific criteria must be met for a provider to be included. These criteria focus on the nature of the free tier and the API's accessibility. For a detailed breakdown of these requirements, refer to the [Inclusion Criteria](#6.1) child page.

In summary, a provider must offer:
*   A permanent free tier, not temporary trials or promotions [contributing.md:22]().
*   No credit card requirement for signup [contributing.md:23]().
*   A REST API for text/LLM inference, not just a web UI [contributing.md:24]().

Sources: [contributing.md:21-30]()

## Submitting a Provider Entry

Adding a new provider involves creating a Pull Request that modifies the `data.json` file. This process requires adherence to specific data fields, notation standards, and the provision of supporting evidence. For a comprehensive guide on how to format your submission and what information is required, please visit the [Submitting a Provider Entry](#6.2) child page.

Key aspects of submitting an entry include:
*   Populating required fields such as `name`, `url`, `country`, `flag`, `baseUrl`, and `description` [contributing.md:12-17]().
*   Defining models with their `id`, `name`, `context`, `max_output`, `modality`, and `rate_limit` [contributing.md:17]().
*   Following existing notation standards for sizes (e.g., `128K`) and rate limits (e.g., `30 RPM, 14,400 RPD`) [contributing.md:34]().
*   Providing a link in the PR description to official documentation confirming the free tier and its limits [contributing.md:18]().
*   **Never directly editing `README.md`** as it is automatically generated [contributing.md:6-7]().

Sources: [contributing.md:10-19](), [contributing.md:32-34]()

---

