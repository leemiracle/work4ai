<!-- source: DeepWiki mcp.deepwiki.com · repo hesreallyhim/awesome-claude-code · page 11 Submission Enforcement and Cooldown System · fetched 2026-11-19 -->

# Submission Enforcement and Cooldown System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [resources/submit_resource_issue.py](resources/submit_resource_issue.py)

</details>



The Submission Enforcement and Cooldown System is a critical security and quality control layer designed to protect the repository from spam, automated bot submissions, and non-compliant resource recommendations. It ensures that all contributions follow the "CSV-first" architecture by gating interactions behind strict validation rules and an escalating penalty system for policy violations.

### System Overview

The system operates primarily through GitHub Actions that intercept new issues and pull requests. It classifies the intent of the contribution, checks the eligibility of the user and the resource, and manages interaction restrictions to rate-limit or ban problematic accounts [.github/workflows/validate-new-issue.yml:1-5]().

#### Intent-to-Entity Mapping
The following diagram illustrates how natural language submissions (Issues) are mapped to internal system states and code entities.

**Submission Classification Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User opens Issue via Web UI Form"]
    end

    subgraph "Code Entity Space"
        B[".github/workflows/validate-new-issue.yml"]
        C["eligibility job"]
        D["validate-resource job"]
        E["github.rest.issues.createComment"]
        F["github.rest.issues.addLabels"]
    end

    A --> B
    B --> C
    C -- "Ineligible" --> E
    C -- "Ineligible" --> F
    C -- "Eligible" --> D
    D -- "Success" --> F
```
Sources: [.github/workflows/validate-new-issue.yml:13-21](), [.github/workflows/validate-new-issue.yml:38-56](), [.github/workflows/validate-new-issue.yml:137-144]()

---

## Submission Enforcement Workflows

The repository employs workflows to ensure that **all** resource recommendations use the official Issue Form template; any attempt to bypass this via the `gh` CLI or direct Pull Requests is strictly forbidden.

Key components include:
*   **Eligibility Gating**: New submissions are checked for maturity requirements, requiring either 100 stars or 14 days of active development [.github/workflows/validate-new-issue.yml:27-28]().
*   **Submission Throttling**: The system enforces a "one open submission per author" rule to prevent bulk spamming [.github/workflows/validate-new-issue.yml:58-67]().
*   **Form Enforcement**: Resource recommendations must be created by human beings using the Web UI issue form, which contains specific checkboxes and required fields [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-113]().
*   **Automated Validation**: The `validate-resource` job triggers Python-based parsing to verify the data structure and content [.github/workflows/validate-new-issue.yml:137-163]().
*   **Label Management**: The workflow dynamically updates labels to `validation-passed` or `validation-failed`, allowing maintainers to quickly filter for ready-to-merge resources [.github/workflows/validate-new-issue.yml:49-52]().

For details, see [Submission Enforcement Workflows](#11.1).

Sources: [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-113](), [.github/workflows/validate-new-issue.yml:13-135](), [.github/workflows/validate-new-issue.yml:137-163]()

---

## Cooldown Protocol

The Cooldown Protocol is a set of rules and escalating penalties designed to deter low-effort or automated spam. It is enforced to maintain the quality of the "Awesome" list, which is intended to be selective.

### Policy Violations
The system targets several specific behaviors that trigger restrictions:
*   **Maturity Violations**: Submitting "immature" projects that fail the 100-star or 14-day age check results in immediate automated closing of the issue [.github/workflows/validate-new-issue.yml:38-56]().
*   **Bypassing Templates**: Attempting to submit recommendations without using the required issue form. The `resources/submit_resource_issue.py` tool is restricted to maintainers with triage/write access to prevent unprivileged automation [resources/submit_resource_issue.py:8-13]().
*   **Checklist Deception**: The form includes a "trap" checkbox (must remain unchecked) to identify users who are not reading the requirements [.github/ISSUE_TEMPLATE/recommend-resource.yml:112-113]().

### Escalation and Interaction
While the bot acts as a mechanical validator, policy violations can lead to users being restricted from interacting with the repository. The `auto-closed` label is applied to track these events [.github/workflows/validate-new-issue.yml:50]().

For details, see [Cooldown Protocol](#11.2).

Sources: [.github/ISSUE_TEMPLATE/recommend-resource.yml:112-113](), [.github/workflows/validate-new-issue.yml:38-56](), [resources/submit_resource_issue.py:8-13]()

---

## Technical Architecture of Enforcement

The enforcement system bridges the user-facing issue form with the internal resource management scripts.

**Validation Data Flow**
```mermaid
sequenceDiagram
    participant U as Contributor
    participant G as GitHub Actions
    participant E as eligibility check
    participant V as resources.parse_issue_form

    U->>G: Opens Issue (Form)
    G->>E: Verify Stars/Age/Open Count
    alt Ineligible
        E->>U: Close Issue + Comment
    else Eligible
        G->>V: Run Validation Pipeline
        V->>G: Return Exit Code
        G->>U: Update Labels/Comments
    end
```
Sources: [.github/workflows/validate-new-issue.yml:13-21](), [.github/workflows/validate-new-issue.yml:137-163](), [resources/submit_resource_issue.py:39-44]()

---

