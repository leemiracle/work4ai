<!-- source: DeepWiki mcp.deepwiki.com · repo The-PR-Agent/pr-agent · page 8 Prompt Engineering & Settings Files · fetched 2026-11-19 -->

# Prompt Engineering & Settings Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pr_agent/custom_merge_loader.py](pr_agent/custom_merge_loader.py)
- [pr_agent/settings/custom_labels.toml](pr_agent/settings/custom_labels.toml)
- [pr_agent/settings/pr_custom_labels.toml](pr_agent/settings/pr_custom_labels.toml)
- [pr_agent/settings/pr_help_docs_headings_prompts.toml](pr_agent/settings/pr_help_docs_headings_prompts.toml)
- [pr_agent/settings/pr_help_docs_prompts.toml](pr_agent/settings/pr_help_docs_prompts.toml)
- [pr_agent/settings/pr_help_prompts.toml](pr_agent/settings/pr_help_prompts.toml)
- [pr_agent/settings/pr_information_from_user_prompts.toml](pr_agent/settings/pr_information_from_user_prompts.toml)
- [pr_agent/settings/pr_questions_prompts.toml](pr_agent/settings/pr_questions_prompts.toml)
- [pr_agent/settings/pr_update_changelog_prompts.toml](pr_agent/settings/pr_update_changelog_prompts.toml)
- [pr_agent/tools/pr_help_message.py](pr_agent/tools/pr_help_message.py)

</details>



This section provides a high-level overview of how PR-Agent manages its logic through structured prompts and configuration files. PR-Agent relies on a combination of TOML-based settings, Jinja2 templating, and YAML response schemas to guide LLM behavior across different tools.

## Prompt Infrastructure Overview

PR-Agent's "intelligence" is defined primarily in `.toml` files located in the `pr_agent/settings/` directory. These files contain the system and user personas that define how the agent interacts with code diffs and user queries.

### Components of a Prompt
1.  **System Persona**: Defines the role (e.g., "Doc-helper" or "PR-Reviewer"), tone, and general constraints [pr_agent/settings/pr_help_prompts.toml:2-9]().
2.  **Jinja2 Templating**: Used to inject dynamic context such as PR descriptions, diffs, and user questions into the prompt at runtime using `Environment` and `StrictUndefined` for safety [pr_agent/tools/pr_help_message.py:51-53]().
3.  **YAML Response Schema**: Most prompts include a Pydantic-style definition of a YAML object that the LLM must return. This ensures that the agent's output can be programmatically parsed by `load_yaml` utilities [pr_agent/settings/pr_help_prompts.toml:12-22]().

### Prompt to Code Mapping
The following diagram illustrates how natural language prompts in TOML files are bridged to the Python execution environment.

**Prompt Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (TOML)"
        A["pr_reviewer_prompts.toml"]
        B["pr_custom_labels.toml"]
        C["pr_help_prompts.toml"]
    end

    subgraph "Code Entity Space (Python)"
        D["TokenHandler"]
        E["jinja2.Environment"]
        F["BaseAiHandler / LiteLLMAIHandler"]
        G["load_yaml() Utility"]
    end

    A --> E
    B --> E
    C --> E
    E --> D["TokenHandler (count_tokens)"]
    D --> F["ai_handler.chat_completion()"]
    F --> G["load_yaml (Parse Response)"]
```
Sources: [pr_agent/tools/pr_help_message.py:33-56](), [pr_agent/settings/pr_help_prompts.toml:1-22](), [pr_agent/settings/pr_custom_labels.toml:1-46]()

---

## Security Model: Custom Merge Loader

To prevent malicious configuration injections, PR-Agent uses a `custom_merge_loader.py`. This loader wraps the Dynaconf settings management to enforce strict security boundaries when merging user-provided configurations (like `.pr_agent.toml` in a repo) with global settings.

### Key Security Constraints
*   **Forbidden Directives**: The loader explicitly blocks keys that allow dynamic file inclusion or code execution, such as `includes`, `preload`, and `settings_module` [pr_agent/custom_merge_loader.py:116-146]().
*   **File Validation**: Only `.toml` files are permitted [pr_agent/custom_merge_loader.py:58-60](), and they are subject to size limits (100MB) to prevent memory exhaustion attacks [pr_agent/custom_merge_loader.py:26-68]().
*   **Nesting Limit**: To prevent stack overflow during parsing, a `MAX_DEPTH` of 50 is enforced during validation [pr_agent/custom_merge_loader.py:112]().

**Security Validation Flow**
```mermaid
graph TD
    subgraph "Configuration Input"
        File[".pr_agent.toml"]
    end

    subgraph "custom_merge_loader.py"
        Load["load() function"]
        SizeCheck["Path.stat().st_size Check"]
        SecVal["validate_file_security()"]
        Forbidden["forbidden_keys_to_reasons Check"]
    end

    File --> Load
    Load --> SizeCheck
    SizeCheck --> SecVal
    SecVal --> Forbidden
    Forbidden -- "Pass" --> Merge["obj.set(k, v)"]
    Forbidden -- "Fail" --> Error["SecurityError / get_logger().error"]
```
Sources: [pr_agent/custom_merge_loader.py:8-101](), [pr_agent/custom_merge_loader.py:116-146]()

---

## Configuration Hierarchy

PR-Agent uses a hierarchical configuration system. The default values are stored in `configuration.toml`, but these can be overridden at multiple levels.

| Level | File / Source | Description |
| :--- | :--- | :--- |
| **Default** | `configuration.toml` | Base settings for all tools, models, and thresholds. |
| **Global** | Global Config | Managed via `use_global_settings_file`. |
| **Repository** | `.pr_agent.toml` | Per-repo overrides (e.g., `extra_instructions` or `enable_custom_labels`) [pr_agent/settings/custom_labels.toml:1-2](). |
| **Environment** | ENV Vars | Highest precedence for secrets and core overrides. |

Sources: [pr_agent/config_loader.py:8-25](), [pr_agent/settings/custom_labels.toml:1-2]()

---

## Child Pages

### [Reviewer & Improve Prompts](#8.1)
Details the prompts used for the `/review` and `/improve` commands. This includes the logic for `PRReview` and `PRCodeSuggestions` schemas, how hunks are formatted for the LLM, and the multi-stage self-reflection process.
*   **Files**: `pr_reviewer_prompts.toml`, `pr_code_suggestions_prompts.toml`, `pr_custom_labels.toml`.

### [Describe, Ask & Other Prompt Files](#8.2)
Covers the utility prompts for describing PRs, answering questions, and generating documentation. It explains how variables like `snippets` and `question` are populated for the `PRHelpMessage` and `PRQuestions` tools.
*   **Files**: `pr_description_prompts.toml`, `pr_help_prompts.toml`, `pr_questions_prompts.toml`, `pr_update_changelog_prompts.toml`, `pr_information_from_user_prompts.toml`.

Sources: [pr_agent/tools/pr_help_message.py:32-46](), [pr_agent/settings/pr_help_prompts.toml:1-10](), [pr_agent/settings/pr_questions_prompts.toml:1-7]()

---

