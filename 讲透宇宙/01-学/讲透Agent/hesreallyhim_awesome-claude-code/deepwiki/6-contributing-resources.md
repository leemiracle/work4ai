<!-- source: DeepWiki mcp.deepwiki.com · repo hesreallyhim/awesome-claude-code · page 6 Contributing Resources · fetched 2026-11-13 -->

# Contributing Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [resources/add_resource.py](resources/add_resource.py)
- [resources/create_resource_pr.py](resources/create_resource_pr.py)
- [resources/ids.py](resources/ids.py)

</details>



This document explains how to contribute new Claude Code resources to the `awesome-claude-code` collection. It covers the contribution methods (GitHub Issues, CLI tools, and Pull Requests), the automated processing workflow, and the eligibility criteria enforced by the system.

For information about the CSV schema and field definitions, see [Resource Metadata Fields](#3.2). For validation requirements that new resources must pass, see [Link Validation System](#7.1). For details on the category system, see [Category Configuration](#8.1).

---

## Contribution Philosophy

The repository implements a **CSV-first workflow** where all contributions ultimately result in entries in `THE_RESOURCES_TABLE_NEW.csv`. This single source of truth approach ensures data consistency across all generated documentation views.

### Core Eligibility Criteria

To maintain high quality, the repository enforces strict eligibility gates for new submissions via `.github/workflows/validate-new-issue.yml` [4:13-135]().

| Criterion | Implementation |
|-----------|---------------|
| **Human-Only Submissions** | Submissions via `gh` CLI or programmatic means are prohibited [CONTRIBUTING.md:49-51]() |
| **Maturity Gate (A)** | At least 14 days of active development since the first commit [CONTRIBUTING.md:15-18]() |
| **Maturity Gate (B)** | OR at least 100 GitHub stars [CONTRIBUTING.md:19-21]() |
| **Single Submission** | You may not recommend more than one resource at a time [CONTRIBUTING.md:23-23]() |
| **Style Guidelines** | Descriptions must be objective, one-line, and avoid sales pitches or emojis [CONTRIBUTING.md:57-58]() |

The `eligibility` job in the validation workflow programmatically checks these conditions by fetching repository metadata and commit history [validate-new-issue.yml:92-135]().

**Sources:** [CONTRIBUTING.md:13-27](), [CONTRIBUTING.md:49-58](), [.github/workflows/validate-new-issue.yml:13-135]()

---

## Contribution Method Architecture

The following diagram maps the contribution pathways to their corresponding code entities and the scripts that handle data transformation.

**Diagram: Contribution Data Flow**

```mermaid
graph TB
    subgraph "Contributor Interface"
        ISSUE["GitHub Issue Form<br/>(recommend-resource.yml)"]
        CLI_INPUT["CLI Interaction<br/>(make add-resource)"]
    end
    
    subgraph "Automation & Logic (Code Entity Space)"
        V_ISSUE["validate-new-issue.yml<br/>(GitHub Action)"]
        PARSE["resources/parse_issue_form.py"]
        ADD_RES["resources/add_resource.py"]
        GEN_ID["resources/ids.py<br/>(generate_resource_id)"]
        CREATE_PR["resources/create_resource_pr.py"]
    end
    
    subgraph "Persistence"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
        README["README.md"]
    end
    
    ISSUE -->|"Triggers"| V_ISSUE
    V_ISSUE -->|"Uses"| PARSE
    V_ISSUE -->|"Maintainer /approve"| CREATE_PR
    
    CLI_INPUT -->|"Invokes"| ADD_RES
    ADD_RES -->|"Mints ID"| GEN_ID
    ADD_RES -->|"Appends"| CSV
    
    CREATE_PR -->|"Appends"| CSV
    CREATE_PR -->|"Calls"| GEN_README["generate_readme.py"]
    GEN_README -->|"Updates"| README
```

**Sources:** [resources/add_resource.py:1-22](), [resources/create_resource_pr.py:1-6](), [resources/ids.py:1-9](), [.github/workflows/validate-new-issue.yml:1-135]()

---

## GitHub Issue Submission (Recommended Method)

The **primary contribution method** is the GitHub Issue template for resource recommendations. This method provides structured input forms and triggers the automated validation pipeline.

### Issue Template Structure
The `recommend-resource.yml` template collects structured data used to populate the CSV.

| Field ID | Input Type | Description |
|----------|------------|-------------|
| `display_name` | Input | The name as it appears in the list [recommend-resource.yml:26-34]() |
| `category` | Dropdown | One of the 17 pre-defined categories [recommend-resource.yml:35-60]() |
| `link` | Input | The main URL (must start with `https://`) [recommend-resource.yml:61-69]() |
| `author_name` | Input | Author's name or GitHub username [recommend-resource.yml:70-78]() |
| `description` | Textarea | 10–500 characters, descriptive and not promotional [recommend-resource.yml:88-96]() |

### Submission Workflow
1. **Validation**: The `validate-resource` job runs `resources/parse_issue_form.py` to ensure the submission is well-formed [.github/workflows/validate-new-issue.yml:137-163]().
2. **Approval**: A maintainer reviews the issue.
3. **Automation**: Upon approval, `resources/create_resource_pr.py` mints a new ID using `generate_resource_id()` [resources/create_resource_pr.py:73-82](), appends the row to the CSV, regenerates the documentation, and opens a Pull Request [resources/create_resource_pr.py:94-117]().

**Sources:** [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-113](), [resources/create_resource_pr.py:73-117](), [.github/workflows/validate-new-issue.yml:137-163]()

---

## Command-Line Submission

For local development or manual maintainer additions, the `resources/add_resource.py` script provides a CLI interface.

### Key CLI Tools
- `make add-resource`: Runs `resources/add_resource.py`, which validates the category against `config.yaml`, checks for duplicate links, and mints a random 8-character hex ID [resources/add_resource.py:4-11]().
- `make generate-resource-id`: A utility to invoke `resources/ids.py` and print a fresh opaque ID [resources/ids.py:16-18]().

The CLI tool ensures that even manual additions honor the canonical 12-column schema and are immediately followed by a documentation regeneration [resources/add_resource.py:126-142]().

**Sources:** [resources/add_resource.py:1-22](), [resources/ids.py:1-18]()

---

## Pull Request Workflow

Direct Pull Requests for adding new resources are generally discouraged in favor of the Issue workflow [CONTRIBUTING.md:46-46](). However, PRs are the standard method for repository maintenance.

The PR process is automated for resources: `resources/create_resource_pr.py` handles the entire flow from checking out a new branch to pushing and creating the PR using the `gh` CLI [resources/create_resource_pr.py:89-117](). It strictly validates that only `README.md` and `THE_RESOURCES_TABLE_NEW.csv` are modified during the resource addition process [resources/create_resource_pr.py:25-47]().

**Sources:** [CONTRIBUTING.md:46-46](), [resources/create_resource_pr.py:25-47](), [resources/create_resource_pr.py:89-117]()

---

## Related Documentation

- For a deep dive into the submission philosophy: [Contribution Overview](#6.1)
- For details on the Issue form and bot validation: [GitHub Issue Submission](#6.2)
- For CLI tool documentation and local setup: [Command-Line Submission](#6.3)
- For PR templates and automated merge process: [Pull Request Workflow](#6.4)

---

