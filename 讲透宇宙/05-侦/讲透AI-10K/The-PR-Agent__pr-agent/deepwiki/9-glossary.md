<!-- source: DeepWiki mcp.deepwiki.com · repo The-PR-Agent/pr-agent · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/usage-guide/additional_configurations.md](docs/docs/usage-guide/additional_configurations.md)
- [docs/docs/usage-guide/changing_a_model.md](docs/docs/usage-guide/changing_a_model.md)
- [pr_agent/algo/__init__.py](pr_agent/algo/__init__.py)
- [pr_agent/algo/ai_handlers/litellm_ai_handler.py](pr_agent/algo/ai_handlers/litellm_ai_handler.py)
- [pr_agent/algo/git_patch_processing.py](pr_agent/algo/git_patch_processing.py)
- [pr_agent/algo/pr_processing.py](pr_agent/algo/pr_processing.py)
- [pr_agent/algo/utils.py](pr_agent/algo/utils.py)
- [pr_agent/git_providers/bitbucket_provider.py](pr_agent/git_providers/bitbucket_provider.py)
- [pr_agent/git_providers/git_provider.py](pr_agent/git_providers/git_provider.py)
- [pr_agent/git_providers/github_provider.py](pr_agent/git_providers/github_provider.py)
- [pr_agent/git_providers/gitlab_provider.py](pr_agent/git_providers/gitlab_provider.py)
- [pr_agent/secret_providers/__init__.py](pr_agent/secret_providers/__init__.py)
- [pr_agent/servers/bitbucket_app.py](pr_agent/servers/bitbucket_app.py)
- [pr_agent/servers/github_app.py](pr_agent/servers/github_app.py)
- [pr_agent/servers/gitlab_webhook.py](pr_agent/servers/gitlab_webhook.py)
- [pr_agent/settings/.secrets_template.toml](pr_agent/settings/.secrets_template.toml)
- [pr_agent/settings/configuration.toml](pr_agent/settings/configuration.toml)
- [pr_agent/settings/pr_description_prompts.toml](pr_agent/settings/pr_description_prompts.toml)
- [pr_agent/settings/pr_reviewer_prompts.toml](pr_agent/settings/pr_reviewer_prompts.toml)
- [pr_agent/tools/pr_code_suggestions.py](pr_agent/tools/pr_code_suggestions.py)
- [pr_agent/tools/pr_description.py](pr_agent/tools/pr_description.py)
- [pr_agent/tools/pr_generate_labels.py](pr_agent/tools/pr_generate_labels.py)
- [pr_agent/tools/pr_reviewer.py](pr_agent/tools/pr_reviewer.py)
- [tests/unittest/test_convert_to_markdown.py](tests/unittest/test_convert_to_markdown.py)
- [tests/unittest/test_extend_patch.py](tests/unittest/test_extend_patch.py)
- [tests/unittest/test_get_max_tokens.py](tests/unittest/test_get_max_tokens.py)
- [tests/unittest/test_litellm_api_key_guard.py](tests/unittest/test_litellm_api_key_guard.py)
- [tests/unittest/test_litellm_reasoning_effort.py](tests/unittest/test_litellm_reasoning_effort.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the PR-Agent project. It serves as a reference for onboarding engineers to understand the internal language and implementation details of the system.

## Core Concepts & Terms

### PR Compression Strategy
The algorithmic process of reducing a large Git diff into a format that fits within an LLM's token limit without losing critical context. This involves pruning deleted hunks, skipping certain file types, and using adaptive token-aware fitting.
*   **Implementation:** `pr_agent/algo/pr_processing.py` handles the high-level logic of choosing between full diffs or compressed versions [pr_agent/algo/pr_processing.py:38-82]().
*   **Key Parameters:** `max_model_tokens`, `patch_extra_lines_before`, and `patch_extra_lines_after` [pr_agent/settings/configuration.toml:33-41]().

### Token Budgeting
The management of available context window space. PR-Agent reserves a portion of the model's `MAX_TOKENS` for the system prompt and the expected AI response (output buffer), allocating the remainder to the PR diff and description.
*   **Implementation:** `TokenHandler` class in `pr_agent/algo/token_handler.py` [pr_agent/algo/token_handler.py:1-20]().
*   **Thresholds:** `OUTPUT_BUFFER_TOKENS_SOFT_THRESHOLD` (1500) and `OUTPUT_BUFFER_TOKENS_HARD_THRESHOLD` (1000) are used to trigger pruning [pr_agent/algo/pr_processing.py:26-27]().

### Hunk
A specific block of changes within a Git diff. In PR-Agent, hunks are often processed with line numbers and "extended" to include surrounding code for better AI understanding. The system uses a custom `__new hunk__` and `__old hunk__` format to present these to the LLM.
*   **Implementation:** `FilePatchInfo` stores hunk data [pr_agent/algo/types.py:1-15]().
*   **Formatting:** Defined in prompt templates like `pr_reviewer_prompts.toml` [pr_agent/settings/pr_reviewer_prompts.toml:17-27]().
*   **Processing:** `decouple_and_convert_to_hunks_with_lines_numbers` in `pr_agent/algo/git_patch_processing.py` [pr_agent/algo/git_patch_processing.py:9-11]().

### Dynamic Context
A feature that allows the agent to expand the code snippet provided to the LLM beyond the immediate diff hunk, attempting to reach the boundaries of the enclosing function or class using AST or regex.
*   **Configuration:** `allow_dynamic_context` and `max_extra_lines_before_dynamic_context` [pr_agent/settings/configuration.toml:38-39]().

### AI Metadata
Information added to diff headers or PR descriptions to assist the AI in identifying specific code regions or providing persistence across multiple tool runs.
*   **Implementation:** `add_ai_metadata_to_diff_files` [pr_agent/algo/pr_processing.py:12-13]().
*   **Trigger:** Enabled via `config.enable_ai_metadata` [pr_agent/settings/configuration.toml:60]().

---

## Technical Architecture Mapping

The following diagram bridges the gap between high-level concepts and the specific code entities that implement them.

### Data Flow: From Diff to Prompt
This diagram shows how raw Git data is transformed by internal classes before being sent to the AI.

```mermaid
graph TD
    subgraph "Git Provider Space"
        GP["GitProvider (Abstract)"]
        GHP["GithubProvider"]
        GLP["GitLabProvider"]
    end

    subgraph "Processing Space"
        PP["pr_processing.py"]
        TH["TokenHandler"]
        GPP["git_patch_processing.py"]
    end

    subgraph "AI Space"
        BAH["BaseAiHandler"]
        LAI["LiteLLMAIHandler"]
    end

    GHP -- "get_diff_files()" --> PP
    GLP -- "get_diff_files()" --> PP
    PP -- "count_tokens()" --> TH
    PP -- "extend_patch()" --> GPP
    GPP -- "Formatted Hunks" --> TH
    TH -- "Final Prompt" --> LAI
    LAI -- "acompletion()" --> LiteLLM["LiteLLM Library"]
```
**Sources:** [pr_agent/git_providers/github_provider.py:32-50](), [pr_agent/algo/pr_processing.py:38-43](), [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30-40]().

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Incremental Review** | A mode (`-i`) that reviews only the changes since the last time the agent reviewed the PR. | [pr_agent/tools/pr_reviewer.py:49-52]() |
| **Self-Reflection** | A second AI pass where the agent reviews its own suggestions to ensure high quality and relevance. | [pr_agent/tools/pr_code_suggestions.py:112-116]() |
| **Committable Suggestion** | A code suggestion formatted as a platform-native suggestion block that the user can apply with one click. | [pr_agent/settings/configuration.toml:134-135]() |
| **Dual Publishing** | Publishing a suggestion both in a summary table and as an inline committable comment based on a score threshold. | [pr_agent/tools/pr_code_suggestions.py:133-135]() |
| **Reasoning Effort** | A parameter for specific models (like OpenAI o1/o3) to control internal "thought" time. | [pr_agent/algo/ai_handlers/litellm_ai_handler.py:16-22]() |
| **Ticket Compliance** | Checking if the PR changes match the requirements of linked Jira/GitHub/GitLab tickets. | [pr_agent/tools/ticket_pr_compliance_check.py:26-30]() |
| **Model Registry** | A hardcoded mapping of model names to their maximum context window sizes. | [pr_agent/algo/__init__.py:1-131]() |

---

## AI Handler & Provider Mapping

This diagram maps the abstraction layers used to support multiple AI models and Git platforms.

```mermaid
classDiagram
    class GitProvider {
        <<abstract>>
        +get_diff_files()
        +publish_comment()
        +get_pr_description()
    }
    class GithubProvider {
        +set_pr(pr_url)
        +publish_code_suggestions()
    }
    class GitLabProvider {
        +publish_inline_comment()
    }
    
    class BaseAiHandler {
        <<abstract>>
        +chat_completion()
    }
    class LiteLLMAIHandler {
        +api_base
        +azure
        +acompletion()
    }

    GitProvider <|-- GithubProvider
    GitProvider <|-- GitLabProvider
    BaseAiHandler <|-- LiteLLMAIHandler
```
**Sources:** [pr_agent/git_providers/git_provider.py:28-30](), [pr_agent/git_providers/github_provider.py:32-33](), [pr_agent/algo/ai_handlers/base_ai_handler.py:18-20](), [pr_agent/algo/ai_handlers/litellm_ai_handler.py:30-37]().

---

## Abbreviations & Jargon

*   **LLM:** Large Language Model (e.g., GPT-4o, Claude 3.7).
*   **GFM:** GitHub Flavored Markdown. Used to check if a provider supports specific formatting like tables or Mermaid diagrams [pr_agent/git_providers/github_provider.py:85-86]().
*   **PR/MR:** Pull Request (GitHub/Bitbucket/Azure) or Merge Request (GitLab). Codebase uses these interchangeably but often defaults to "PR" in tool names [pr_agent/tools/pr_description.py:33-35]().
*   **CLI Mode:** When the agent is run from a terminal rather than as a webhook service [pr_agent/settings/configuration.toml:43]().
*   **Extended Thinking:** A specific feature for Claude reasoning models that allows for larger internal reasoning budgets [pr_agent/settings/configuration.toml:62-65]().
*   **Persistent Comment:** A single comment that the agent updates repeatedly instead of posting new comments for every run [pr_agent/settings/configuration.toml:88]().
*   **Model Weak/Reasoning:** Configuration aliases for specific tasks; `model_weak` is used for simpler tasks like description generation, while `model_reasoning` is for complex self-reflection [pr_agent/algo/utils.py:34-40]().

**Sources:** [pr_agent/settings/configuration.toml:1-155](), [pr_agent/algo/__init__.py:1-131](), [pr_agent/tools/pr_code_suggestions.py:34-152](), [pr_agent/algo/utils.py:34-79]().