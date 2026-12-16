<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/reasoning-bank · extra page Dynamic Prompting System · fetched 2026-11-24 -->

# Dynamic Prompting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WebArena/agents/legacy/dynamic_prompting.py](WebArena/agents/legacy/dynamic_prompting.py)
- [WebArena/agents/legacy/utils/__init__.py](WebArena/agents/legacy/utils/__init__.py)
- [WebArena/agents/legacy/utils/chat_api.py](WebArena/agents/legacy/utils/chat_api.py)
- [WebArena/agents/legacy/utils/llm_utils.py](WebArena/agents/legacy/utils/llm_utils.py)
- [WebArena/agents/legacy/utils/prompt_templates.py](WebArena/agents/legacy/utils/prompt_templates.py)

</details>



The Dynamic Prompting System is the core engine used by the legacy WebArena agents to construct, manage, and optimize LLM prompts in real-time. It provides a structured way to handle large observations (like HTML or Accessibility Trees) by implementing a "shrinkable" pattern that ensures prompts stay within the model's token limits while preserving critical task information.

## Core Architecture: Shrinkable & Trunkater

The system is built on a hierarchy of classes that allow prompt components to be dynamically resized.

### PromptElement
The base class `PromptElement` [WebArena/agents/legacy/dynamic_prompting.py:90-96]() defines the visibility and example-providing capabilities of a prompt segment. It allows elements to be toggled based on the `Flags` configuration through the `is_visible` property [WebArena/agents/legacy/dynamic_prompting.py:140-145](). It provides standard interfaces for returning the `prompt`, `abstract_ex`, and `concrete_ex` strings, which are automatically hidden (returned as empty strings) if the element is not active [WebArena/agents/legacy/dynamic_prompting.py:115-138]().

### Shrinkable Interface
The `Shrinkable` abstract class [WebArena/agents/legacy/dynamic_prompting.py:161-172]() defines a `shrink()` method. Any prompt component that might exceed token budgets (e.g., a long history or a massive DOM tree) implements this interface to progressively reduce its size.

### Trunkater Pattern
`Trunkater` [WebArena/agents/legacy/dynamic_prompting.py:174-192]() is a concrete implementation of `Shrinkable`. It uses a `shrink_speed` strategy to delete lines from the `_prompt` once a certain number of shrink iterations (`start_trunkate_iteration`) have been reached. This is typically used for text-heavy observations like logs or historical actions.

### Token Management Flow
The `fit_tokens` utility [WebArena/agents/legacy/dynamic_prompting.py:194-210]() orchestrates the shrinking process. It calculates the current token count using `tiktoken` (via `count_tokens` in `llm_utils.py` [WebArena/agents/legacy/utils/llm_utils.py:179-185]()) and repeatedly calls `shrink()` on the `Shrinkable` element until the prompt fits the `max_prompt_tokens` budget or reaches `max_iterations`.

**Prompt Optimization Logic**
```mermaid
graph TD
    A["MainPrompt Object"] --> B["fit_tokens()"]
    B --> C{"Tokens > Max?"}
    C -- "Yes" --> D["Shrinkable.shrink()"]
    D --> E["Recalculate Tokens"]
    E --> C
    C -- "No" --> F["Final Prompt String"]
    
    subgraph "Code Entities"
    D -.-> D1["Trunkater.shrink()"]
    D -.-> D2["Observation.shrink()"]
    B -.-> B1["llm_utils.count_tokens()"]
    end
```
Sources: [WebArena/agents/legacy/dynamic_prompting.py:161-192](), [WebArena/agents/legacy/dynamic_prompting.py:194-210](), [WebArena/agents/legacy/utils/llm_utils.py:179-185]()

## Flags Configuration

The `Flags` dataclass [WebArena/agents/legacy/dynamic_prompting.py:42-71]() acts as the central configuration hub for the prompting engine. It determines which modalities and features are active during prompt construction.

| Flag | Description |
| :--- | :--- |
| `use_html` | Whether to include the raw or pruned HTML in the prompt [WebArena/agents/legacy/dynamic_prompting.py:44](). |
| `use_ax_tree` | Enables the inclusion of the Accessibility Tree [WebArena/agents/legacy/dynamic_prompting.py:45](). |
| `use_history` | Includes previous turns in the conversation [WebArena/agents/legacy/dynamic_prompting.py:50](). |
| `use_diff` | Enables differential observation (showing what changed since the last step) [WebArena/agents/legacy/dynamic_prompting.py:53](). |
| `use_screenshot` | Controls multi-modal injection of images [WebArena/agents/legacy/dynamic_prompting.py:63](). |
| `action_space` | Defines the allowed syntax (e.g., `bid`, `coord`, `nav`) [WebArena/agents/legacy/dynamic_prompting.py:58-60](). |
| `max_prompt_tokens` | The hard limit for the `fit_tokens` utility [WebArena/agents/legacy/dynamic_prompting.py:65](). |

Sources: [WebArena/agents/legacy/dynamic_prompting.py:42-71]()

## MainPrompt Composition

The `MainPrompt` class (and its variants) aggregates multiple `PromptElement` objects into a single cohesive message. It typically includes:

1.  **System Instructions**: High-level goals and constraints.
2.  **Examples**: Abstract or concrete examples defined in `PromptElement._abstract_ex` or `_concrete_ex` [WebArena/agents/legacy/dynamic_prompting.py:120-137]().
3.  **Observations**: The current state of the web page (HTML, AXTree).
4.  **Differential Logs**: Generated via `difflib` to show changes [WebArena/agents/legacy/dynamic_prompting.py:20-21]().

### Differential Observations (Diff/ndiff)
When `use_diff` is enabled [WebArena/agents/legacy/dynamic_prompting.py:53](), the system uses `difflib` to compare the previous state with the current state. This allows the LLM to focus on the effects of its last action rather than re-processing the entire page state.

Sources: [WebArena/agents/legacy/dynamic_prompting.py:20-21](), [WebArena/agents/legacy/dynamic_prompting.py:53]()

## Multi-modal Screenshot Injection

For models with vision capabilities (detected via `ChatModelArgs.has_vision()` [WebArena/agents/legacy/utils/chat_api.py:137-143]()), the system injects screenshots directly into the message stream.

1.  **Image Processing**: Screenshots are converted to JPEG and then to Base64 strings using `image_to_jpg_base64_url` [WebArena/agents/legacy/utils/llm_utils.py:37-38]().
2.  **Message Formatting**: The `ChatOpenAI`, `ChatGemini`, or `ChatClaude` clients in `chat_api.py` wrap these strings into the appropriate structure for the specific API [WebArena/agents/legacy/utils/chat_api.py:92-112]().

**Data Flow: Observation to LLM Message**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Task["'Find the price'"]
    Obs["Current Page State"]
    end

    subgraph "Code Entity Space"
    Browser["BrowserGym Observation"] --> HTML["html_type: pruned_html"]
    Browser --> SS["Screenshot (bytes)"]
    HTML --> PE["PromptElement (AXTree/HTML)"]
    SS --> LLU["llm_utils.image_to_jpg_base64_url"]
    PE --> MP["MainPrompt"]
    MP --> FIT["fit_tokens()"]
    FIT --> CMA["ChatModelArgs.make_chat_model()"]
    LLU --> CMA
    CMA --> MSG["HumanMessage / SystemMessage"]
    end
```
Sources: [WebArena/agents/legacy/utils/llm_utils.py:34-38](), [WebArena/agents/legacy/utils/chat_api.py:92-124](), [WebArena/agents/legacy/dynamic_prompting.py:44-63]()

## Retry and Parsing Logic

The system includes robust retry mechanisms to handle malformed LLM outputs or API rate limits.

*   **`retry` function**: Queries the model using `chat.invoke(messages)` [WebArena/agents/legacy/utils/llm_utils.py:90]() and uses a provided `parser` function [WebArena/agents/legacy/utils/llm_utils.py:105](). If parsing fails, it appends a `retry_message` to the conversation and tries again up to `n_retry` times [WebArena/agents/legacy/utils/llm_utils.py:113-115]().
*   **`retry_parallel`**: Similar to `retry`, but handles models that generate multiple completions in parallel via `chat.generate([messages])` [WebArena/agents/legacy/utils/llm_utils.py:148](), selecting the best valid answer based on a score [WebArena/agents/legacy/utils/llm_utils.py:162-169]().
*   **Rate Limit Handling**: `_extract_wait_time` [WebArena/agents/legacy/utils/llm_utils.py:40-45]() parses OpenAI `RateLimitError` messages to determine how long to sleep before retrying [WebArena/agents/legacy/utils/llm_utils.py:91-95]().

Sources: [WebArena/agents/legacy/utils/llm_utils.py:48-115](), [WebArena/agents/legacy/utils/llm_utils.py:118-176]()

---

