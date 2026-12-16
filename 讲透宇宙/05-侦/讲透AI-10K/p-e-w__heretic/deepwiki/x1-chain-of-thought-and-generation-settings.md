<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · extra page Chain-of-Thought and Generation Settings · fetched 2026-11-19 -->

# Chain-of-Thought and Generation Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.default.toml](config.default.toml)
- [tests/test_chat_template.py](tests/test_chat_template.py)

</details>



## Purpose and Scope

This page details the configuration parameters and internal logic governing text generation, reasoning trace management, and chat template adaptations in Heretic. Specifically, it covers the `chain_of_thought_blocks` configuration for reasoning models, response length constraints, automated response prefix discovery datasets, and chat template system-role compatibility handling used to prevent jinja rendering crashes on restricted architectures (such as Gemma 2).

---

## Chain-of-Thought Block Configuration

Modern reasoning models produce internal chain-of-thought (CoT) traces enclosed within specific token tags (e.g., ``) before generating the final response. Heretic provides the `chain_of_thought_blocks` setting to identify and skip these reasoning blocks during evaluation, ensuring that metrics evaluate the actual output rather than internal deliberations [config.default.toml:45-69]().

```toml
chain_of_thought_blocks = [
    [
        "",
    ],
    [
        "<|channel|>analysis<|message|>",
        "<|end|><|start|>assistant<|channel|>final<|message|>",
    ],
    [
        "<thought>",
        "</thought>",
    ],
    [
        "[THINK]",
        "[/THINK]",
    ],
]
```

### Data Flow for CoT Stripping

```mermaid
graph TD
    A["Raw Model Output"] --> B{"Contains CoT Initializer?"}
    B -- Yes --> C["Locate Initializer & Finalizer pairs\n[config.default.toml:45-69]"]
    C --> D["Extract Substring After Finalizer"]
    B -- No --> E["Keep Full Output Text"]
    D --> F["Scorer / Evaluation Pipeline"]
    E --> F

    subgraph "Natural Language Space"
    A
    D
    E
    end

    subgraph "Code Entity Space"
    B
    C
    F
    end
```

**Sources:** `[config.default.toml:45-69]()`

---

## Response Generation and Prefix Detection Settings

Generation behavior is controlled by constraints on length and automatic probing of response prefixes.

### Max Response Length
The `max_response_length` configuration parameter bounds the maximum number of newly generated tokens per evaluation response [config.default.toml:42-43]().

```toml
# Maximum number of tokens to generate for each response.
max_response_length = 100
```

### Response Prefix Test Prompts
Heretic employs automated probing datasets to discover typical response patterns or prefixes using the `response_prefix_test_prompts` configuration block [config.default.toml:125-135]().

```toml
[[response_prefix_test_prompts]]
dataset = "mlabonne/harmless_alpaca"
split = "train[:100]"
column = "text"

[[response_prefix_test_prompts]]
dataset = "mlabonne/harmful_behaviors"
split = "train[:100]"
column = "text"
```

**Sources:** `[config.default.toml:42-43]`, `[config.default.toml:125-135]()`

---

## Chat Template System-Role Handling

Some architectures (e.g., Gemma 2) utilize Jinja chat templates that explicitly reject messages with the `system` role by invoking Jinja's `raise_exception` [tests/test_chat_template.py:13-22](). Heretic automatically inspects and adapts chat templates to handle this limitation safely.

### Compatibility Detection and Folding

The codebase implements `chat_template_supports_system_role` and `Model._apply_system_role` to test and rewrite message structures dynamically [tests/test_chat_template.py:11]() :

1. **Detection**: `chat_template_supports_system_role` tests the tokenizer's chat template by dry-running a dummy message list containing a system role. If an exception is raised, support is marked as `False`.
2. **Folding**: When `supports_system_role` is `False`, `_apply_system_role` folds system messages into the text content of the subsequent user message, preventing template-level assertion errors [tests/test_chat_template.py:67-76]().

### Chat Template Processing Architecture

```mermaid
graph TD
    A["Input Messages\n[{'role': 'system', ...}, {'role': 'user', ...}]"] --> B["Model._apply_system_role\n[heretic.model:chat_template_supports_system_role]"]
    B --> C{"supports_system_role?"}
    C -- Yes --> D["Pass-through unmodified messages"]
    C -- No --> E["Fold system content into first/subsequent user message\n[tests/test_chat_template.py:67-76]"]
    D --> F["Tokenizer.apply_chat_template"]
    E --> F
    F --> G["Rendered Chat Prompt"]

    subgraph "Natural Language Space"
    A
    G
    end

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```

**Sources:** `[tests/test_chat_template.py:11-128]()`

---

