<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/awesome-harness-engineering · page 5 Contributing to the List · fetched 2026-11-13 -->

# Contributing to the List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The **Awesome Harness Engineering** repository is a curated collection of resources dedicated to the technical discipline of shaping environments for AI agents. This page provides a high-level overview of how to contribute new resources, the standards for inclusion, and the automated validation processes that maintain the list's integrity.

## Contribution Overview

To maintain the high technical quality of the list, every contribution must adhere to specific scope requirements and formatting rules. We prioritize primary sources that provide concrete guidance on context engineering, tool design, and agent evaluation over generic AI news or marketing materials.

The contribution process is governed by two main pillars:
1.  **Human Review**: Guided by the standards in `CONTRIBUTING.md` and enforced via the `pull_request_template.md`.
2.  **Automated Validation**: Powered by a GitHub Actions workflow that verifies link health and availability.

### High-Level Workflow

The following diagram illustrates the lifecycle of a contribution from the initial proposal to the automated CI checks.

**Contribution Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Contributor identifies resource"] --> B["Draft description with 'harness angle'"]
    end

    subgraph "Code Entity Space"
        B --> C["Modify README.md"]
        C --> D["Open PR using .github/pull_request_template.md"]
        D --> E["Trigger .github/workflows/link-check.yml"]
        E --> F{"lychee-action status"}
        F -- "Success" --> G["Maintainer Review"]
        F -- "Failure" --> H["Fix broken links"]
        H --> E
    end
```
Sources: [.github/workflows/link-check.yml:1-31](), [.github/pull_request_template.md:1-16](), [CONTRIBUTING.md:1-61]()

## Key Guidelines

### What Belongs in the List
The repository focuses on the "harness"—the infrastructure and constraints surrounding the model. Contributions should focus on:
*   **Context & State**: Management of working memory and KV-cache.
*   **Tooling**: Environment control, sandboxing, and MCP implementations.
*   **Reliability**: Evals, grading, and orchestration patterns like resumability.
*   **Local Specs**: Standards like `AGENTS.md` or workflow scaffolding.

For details on the quality bar and specific entry formats, see [Contribution Guidelines & Entry Format](#5.1).

### The Pull Request Process
Every Pull Request must satisfy a checklist defined in the repository's template to ensure consistency.

| Requirement | Description |
| :--- | :--- |
| **Relevance** | Must be directly related to harness engineering, not just broad AI. |
| **Uniqueness** | The resource must not already exist in the `README.md`. |
| **Placement** | Must be placed in the most specific applicable section. |
| **Format** | Must follow the `[Name](URL) - Description` markdown pattern. |

Sources: [CONTRIBUTING.md:5-19](), [CONTRIBUTING.md:29-35](), [.github/pull_request_template.md:5-12]()

## Automated Link Validation

To prevent "link rot" and ensure all resources remain reachable, the repository utilizes an automated CI pipeline.

**Link Check System Architecture**
```mermaid
graph LR
    subgraph "CI Environment"
        workflow[".github/workflows/link-check.yml"]
        lychee["lycheeverse/lychee-action@v2"]
    end

    subgraph "Target Files"
        readme["README.md"]
        contributing["CONTRIBUTING.md"]
    end

    workflow --> lychee
    lychee -- "scans" --> readme
    lychee -- "scans" --> contributing
    lychee -- "ignores" --> exclusions["OpenAI Docs (Regex)"]
```

The validation engine, `lychee`, is configured to run on every push to `main` and every Pull Request. It specifically targets `README.md` and `CONTRIBUTING.md` while excluding certain domains that may have aggressive rate-limiting or specific path structures.

For details on the CI configuration and handling failures, see [CI/CD: Automated Link Validation](#5.2).

Sources: [.github/workflows/link-check.yml:1-31]()

---

## Detailed Sub-Pages

### [Contribution Guidelines & Entry Format](#5.1)
Details the `CONTRIBUTING.md` rules: what belongs (harness-specific resources), what does not (generic AI news), the markdown entry format, placement logic, and the quality bar (primary sources, non-duplicative, reachable, specific).

### [CI/CD: Automated Link Validation](#5.2)
Documents the lychee-based GitHub Actions link-check workflow (`.github/workflows/link-check.yml`): triggers (push to main, PRs), excluded domains (OpenAI docs), target files (`README.md`, `CONTRIBUTING.md`), and how to handle failures.

---

