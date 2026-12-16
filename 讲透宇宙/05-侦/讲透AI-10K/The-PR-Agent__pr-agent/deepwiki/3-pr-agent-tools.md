<!-- source: DeepWiki mcp.deepwiki.com · repo The-PR-Agent/pr-agent · page 3 PR-Agent Tools · fetched 2026-11-19 -->

# PR-Agent Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/overview/data_privacy.md](docs/docs/overview/data_privacy.md)
- [docs/docs/tools/describe.md](docs/docs/tools/describe.md)
- [docs/docs/tools/help.md](docs/docs/tools/help.md)
- [docs/docs/tools/improve.md](docs/docs/tools/improve.md)
- [docs/docs/tools/index.md](docs/docs/tools/index.md)
- [docs/docs/tools/review.md](docs/docs/tools/review.md)
- [docs/docs/usage-guide/mail_notifications.md](docs/docs/usage-guide/mail_notifications.md)
- [pr_agent/agent/pr_agent.py](pr_agent/agent/pr_agent.py)
- [pr_agent/cli.py](pr_agent/cli.py)
- [pr_agent/servers/github_action_runner.py](pr_agent/servers/github_action_runner.py)
- [pr_agent/servers/github_polling.py](pr_agent/servers/github_polling.py)
- [pr_agent/servers/help.py](pr_agent/servers/help.py)

</details>



This page provides a high-level overview of the suite of tools available in PR-Agent. Each tool is designed to automate a specific part of the Pull Request lifecycle, from initial description and labeling to deep code review and interactive questioning.

PR-Agent tools follow common architectural patterns, including the use of `TokenHandler` for context management, `retry_with_fallback_models` for LLM resilience, and Jinja2-based prompt templates for flexible communication with AI models.

### Tool Orchestration and Commands

The `PRAgent` class acts as the central dispatcher, mapping user commands to specific tool classes via the `command2class` dictionary.

| Command | Tool Class | Primary Function |
| :--- | :--- | :--- |
| `/describe` | `PRDescription` | Generates PR title, summary, walkthrough, and labels. |
| `/review` | `PRReviewer` | Provides feedback on issues, security, and effort. |
| `/improve` | `PRCodeSuggestions` | Proposes specific code changes and refactors. |
| `/ask` | `PRQuestions` | Answers free-text questions about the PR content. |
| `/ask_line` | `PR_LineQuestions` | Answers questions about specific code lines. |
| `/add_docs` | `PRAddDocs` | Generates docstrings for new components. |
| `/generate_labels` | `PRGenerateLabels` | Assigns custom or generic labels based on diff analysis. |
| `/update_changelog` | `PRUpdateChangelog` | Updates `CHANGELOG.md` with PR changes. |
| `/similar_issue` | `PRSimilarIssue` | Finds related issues in the repository. |

**Sources:**
- [pr_agent/agent/pr_agent.py:24-44]()
- [pr_agent/servers/help.py:3-14]()
- [docs/docs/tools/index.md:5-16]()

---

### Command Dispatch Mapping

The following diagram bridges the Natural Language commands (invoked by users in PR comments or CLI) to the internal Python classes and the prompt configuration files that govern their behavior.

**Command to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Commands)"
        C1["/describe"]
        C2["/review"]
        C3["/improve"]
        C4["/ask"]
        C5["/add_docs"]
    end

    subgraph "Code Entity Space (pr_agent/tools/)"
        T1["PRDescription"]
        T2["PRReviewer"]
        T3["PRCodeSuggestions"]
        T4["PRQuestions"]
        T5["PRAddDocs"]
    end

    subgraph "Prompt Configuration (pr_agent/settings/)"
        P1["pr_description_prompts.toml"]
        P2["pr_reviewer_prompts.toml"]
        P3["code_suggestions_prompts.toml"]
        P4["pr_questions_prompts.toml"]
        P5["pr_add_docs.toml"]
    end

    C1 --> T1
    C2 --> T2
    C3 --> T3
    C4 --> T4
    C5 --> T5

    T1 -.-> P1
    T2 -.-> P2
    T3 -.-> P3
    T4 -.-> P4
    T5 -.-> P5
```
**Sources:**
- [pr_agent/agent/pr_agent.py:24-44]()
- [pr_agent/servers/help.py:4-11]()

---

### Core Tool Groups

#### [Review Tool (/review)](#3.1)
The `PRReviewer` tool performs a multi-faceted analysis of the PR. It identifies potential bugs, security vulnerabilities, and provides an estimate of the "Review Effort" (e.g., `review effort [x/5]`). It supports incremental reviews and can be configured to require specific sub-sections like `require_tests_review` or `require_security_review`.
*For details, see [Review Tool (/review)](#3.1).*

#### [Code Suggestions Tool (/improve)](#3.2)
`PRCodeSuggestions` focuses on actionable improvements. It supports two main presentation modes: a **Table** (default, reduced noise) and **Inline Committable** comments. It can be extended with `extra_instructions` or repository-specific `best_practices.md` files to tailor suggestions to project standards.
*For details, see [Code Suggestions Tool (/improve)](#3.2).*

#### [Describe Tool (/describe) & Label Generation](#3.3)
`PRDescription` automates PR documentation. It generates structured content including a summary, walkthrough table, and optional Mermaid sequence diagrams. It uses a marker-based system (e.g., `pr_agent:walkthrough`) to allow users to define exactly where AI content should be injected while preserving manual descriptions.
*For details, see [Describe Tool (/describe) & Label Generation](#3.3).*

#### [Ask, Add Docs, Update Changelog & Other Tools](#3.4)
This group includes interactive and utility tools. `/ask` allows developers to query the AI about specific logic. `/add_docs` identifies components missing documentation and generates docstrings. `/update_changelog` automates the maintenance of the project's `CHANGELOG.md` file based on the PR diff.
*For details, see [Ask, Add Docs, Update Changelog & Other Tools](#3.4).*

#### [Ticket Context & Compliance](#3.5)
PR-Agent integrates with ticketing systems like Jira and GitHub Issues. When `require_ticket_analysis_review` is enabled, the agent fetches ticket details to verify if the PR changes actually fulfill the stated requirements, providing a compliance classification.
*For details, see [Ticket Context & Compliance](#3.5).*

---

### Common Patterns and Infrastructure

Tools are built upon a shared foundation to ensure consistency and efficiency:

1.  **Token Management**: Tools use token thresholds and compression strategies to ensure large diffs fit within LLM limits.
2.  **Configuration Overrides**: Every tool supports runtime configuration via CLI flags or comment arguments (e.g., `/improve --pr_code_suggestions.commitable_code_suggestions=true`).
3.  **Language Localization**: The `PRAgent` dispatcher automatically appends language instructions to `extra_instructions` if a `response_language` other than English is configured.
4.  **Persistent Comments**: Tools like `PRReviewer` and `PRDescription` support `persistent_comment` mode, where they update a single existing comment to minimize notification fatigue.

**Common Tool Logic Flow**
```mermaid
graph LR
    subgraph "Entrypoints"
        CLI["pr_agent/cli.py"]
        GA["github_action_runner.py"]
        Poll["github_polling.py"]
    end

    CLI & GA & Poll --> Dispatch["PRAgent._handle_request()"]
    Dispatch --> Settings["apply_repo_settings()"]
    Settings --> Tool["ToolClass.run()"]
    
    subgraph "Execution Foundation"
        Tool --> AI["LiteLLMAIHandler"]
        Tool --> Git["GitProvider (GitHub/GitLab/etc)"]
    end
```

**Sources:**
- [pr_agent/agent/pr_agent.py:54-100]()
- [pr_agent/agent/pr_agent.py:106-119]()
- [docs/docs/tools/improve.md:59-83]()
- [docs/docs/tools/describe.md:153-174]()
- [docs/docs/tools/review.md:58-68]()
- [pr_agent/servers/github_action_runner.py:130-141]()

---

