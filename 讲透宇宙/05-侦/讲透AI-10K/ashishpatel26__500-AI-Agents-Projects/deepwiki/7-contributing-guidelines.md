<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Agents-Projects · page 7 Contributing Guidelines · fetched 2026-11-19 -->

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/link-checker.yml](.github/workflows/link-checker.yml)
- [.github/workflows/markdown-lint.yml](.github/workflows/markdown-lint.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/star-history.yml](.github/workflows/star-history.yml)
- [.markdownlint-cli2.jsonc](.markdownlint-cli2.jsonc)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)
- [images/star-history.svg](images/star-history.svg)
- [scripts/star-history.mjs](scripts/star-history.mjs)

</details>



This document outlines the technical requirements and workflows for contributing to the 500-AI-Agents-Projects repository. It covers the standardized agent structure, metadata requirements, and the CI/CD checks that govern the repository's quality and legal compliance.

## Contribution Overview

The repository accepts two primary types of contributions: additions to the curated catalog of external links and locally runnable agent implementations within the `agents/` directory.

### What to Contribute
*   **New Agent Projects**: Single- or multi-agent code, notebooks, or demos [CONTRIBUTION.md:14-14]().
*   **Templates**: Boilerplates for reactive, planning-based, or LLM-based agents [CONTRIBUTION.md:15-15]().
*   **Integrations**: Observability tools, simulators, or environment wrappers [CONTRIBUTION.md:16-16]().
*   **Shared Tooling**: Evaluation harnesses, benchmarks, and dataset loaders [CONTRIBUTION.md:17-17]().

Sources: [CONTRIBUTION.md:13-20]()

## The Five-File Agent Layout

All agents added to the `agents/` directory must follow a strict five-file schema to ensure they are discoverable by the React Atlas web application and maintainable by the community. Agents are stored in `agents/NN-agent-name/`, where `NN` is the next available integer [CONTRIBUTION.md:27-29]().

### Standard File Requirements
| File | Purpose | Requirement |
| :--- | :--- | :--- |
| `README.md` | Documentation | Must include quick start commands and sample output [CONTRIBUTION.md:31-31](). |
| `agent.py` | Entrypoint | The main runnable script; must execute in under 10 minutes [CONTRIBUTION.md:32-32](). |
| `requirements.txt` | Dependencies | Pinned versions for reproducibility [CONTRIBUTION.md:34-34](). |
| `.env.example` | Environment | Placeholder values for all required API keys [CONTRIBUTION.md:35-35](). |
| `metadata.yaml` | Catalog Data | Machine-readable metadata for the web frontend [CONTRIBUTION.md:36-36](). |

Sources: [CONTRIBUTION.md:24-37]()

## Metadata Schema (`metadata.yaml`)

The `metadata.yaml` file is critical for the `content.js` data layer in the React Atlas SPA to correctly categorize and display the agent.

```yaml
title: web-research-agent
description: Searches the web for a topic and synthesizes a report
author: your-github-username
language: python
framework: langgraph        # Options: langgraph, crewai, autogen, agno, llamaindex, other
tags: [research, rag]
industry: general
difficulty: intermediate    # Options: beginner, intermediate, advanced
llm: gpt-4o-mini
entrypoint: agent.py
requirements: requirements.txt
```

Sources: [CONTRIBUTION.md:44-57]()

## Model and Data Hygiene

To keep the repository lightweight and legally compliant, contributors must adhere to strict data policies:
*   **No Binaries**: Do not commit large datasets or model checkpoints [CONTRIBUTION.md:78-78]().
*   **External Hosting**: Use Hugging Face, S3, or Zenodo for large assets [CONTRIBUTION.md:79-79]().
*   **Download Scripts**: Provide a `download.sh` or `download.py` if the agent requires external weights [CONTRIBUTION.md:79-80]().
*   **Licensing**: State dataset licenses and attribution clearly in the `README.md` [CONTRIBUTION.md:81-82]().

Sources: [CONTRIBUTION.md:77-84]()

## Development Workflow & DCO

The repository enforces the **Developer Certificate of Origin (DCO)** to ensure all contributions are compatible with the MIT license.

### Commit Sign-off
Every commit must be signed using `git commit -s`. This appends a `Signed-off-by: Name <email>` line to the commit message [CONTRIBUTION.md:117-123](). The `.github/workflows/dco.yml` action validates this on every PR by comparing the sign-off to the commit author [dco.yml:29-38]().

### Technical Workflow
```mermaid
sequenceDiagram
    participant C as Contributor
    participant G as GitHub Actions
    participant M as Maintainer
    
    C->>C: git commit -s -m "feat: new agent"
    C->>G: Push PR
    activate G
    G->>G: Run dco.yml (Sign-off check)
    G->>G: Run markdown-lint.yml
    G->>G: Run link-checker.yml (README.md)
    deactivate G
    G-->>C: Check Failures (if any)
    C->>C: git rebase --signoff origin/main
    C->>G: Force Push
    G->>M: Checks Pass -> Request Review
    M->>G: Merge PR
    G->>G: Trigger star-history.yml (Weekly)
```

*Diagram: The lifecycle of a contribution from commit to merge.*

Sources: [CONTRIBUTION.md:107-145](), [.github/workflows/dco.yml:1-13](), [.github/workflows/markdown-lint.yml:1-20]()

## CI/CD and Linting Checks

The repository utilizes several automated checks to maintain code and documentation quality:

### Markdown Linting
The `.github/workflows/markdown-lint.yml` workflow uses `markdownlint-cli2` to scan all `.md` files [markdown-lint.yml:24-28](). The configuration in `.markdownlint-cli2.jsonc` disables cosmetic rules like line length (`MD013`) to accommodate large tables but enforces structural integrity:
*   `MD011`: Reversed link syntax [markdownlint-cli2.jsonc:21-21]().
*   `MD042`: Empty links [markdownlint-cli2.jsonc:21-21]().
*   `MD024`: Duplicate headings [markdownlint-cli2.jsonc:23-23]().

### Link Checking
The `.github/workflows/link-checker.yml` workflow runs weekly and on PRs affecting `README.md` [link-checker.yml:4-12](). It uses `lycheeverse/lychee-action` to ensure all external resource links remain active [link-checker.yml:25-42]().

### Smoke Testing
Contributors are encouraged to include a lightweight smoke test that can be run quickly in CI to verify the agent's core logic without consuming excessive LLM credits [CONTRIBUTION.md:90-90]().

Sources: [.github/workflows/markdown-lint.yml:1-27](), [.markdownlint-cli2.jsonc:1-25](), [.github/workflows/link-checker.yml:1-42]()

## PR Checklist

Before submitting a Pull Request, ensure the following:
1.  [ ] Branch follows `feat/<desc>` or `fix/<desc>` naming [CONTRIBUTION.md:109-109]().
2.  [ ] Every commit is signed off (`git commit -s`) [CONTRIBUTION.md:110-110]().
3.  [ ] `metadata.yaml` is present and valid [CONTRIBUTION.md:111-111]().
4.  [ ] Real sample output is pasted into the agent's `README.md` [CONTRIBUTION.md:112-112]().
5.  [ ] No secrets or API keys are committed [CONTRIBUTION.md:113-113]().
6.  [ ] The branch is rebased onto the current `main` [CONTRIBUTION.md:114-114]().

Sources: [CONTRIBUTION.md:107-116]()

---

