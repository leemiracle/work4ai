<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · extra page LLM Renamer and Prompt Design · fetched 2026-11-16 -->

# LLM Renamer and Prompt Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llm/ladder.rs](src/llm/ladder.rs)
- [src/llm/renamer.rs](src/llm/renamer.rs)

</details>



The `LlmRenamer` serves as the primary bridge between the synchronous code transformation engine and the asynchronous LLM provider layer. It implements the `Renamer` trait, allowing the symbol walker to request descriptive names for obfuscated identifiers based on their surrounding code context.

## LlmRenamer Implementation

The `LlmRenamer` structure encapsulates an `Arc<Ladder>` for LLM communication and a `tokio::runtime::Handle` to bridge the synchronous walker to the asynchronous network calls [src/llm/renamer.rs:19-22]().

Because the `Renamer` trait is synchronous, `LlmRenamer` uses `Handle::block_on` to execute the async `Ladder::call` [src/llm/renamer.rs:54-56](). This requires the renamer to be invoked from a non-async thread (e.g., via `spawn_blocking`) to avoid panicking the Tokio runtime [src/llm/renamer.rs:14-18]().

### Data Flow: Sync to Async Bridge

```mermaid
flowchart TD
    subgraph "Sync Code Space (Renamer Trait)"
        Walker["Renamer::rename_all_identifiers"] -- "Calls" --> LlmRenamer["LlmRenamer::rename(original, context)"]
    end

    subgraph "Async Network Space (Ladder)"
        LlmRenamer -- "runtime.block_on()" --> Ladder["Ladder::call(system, user, schema)"]
        Ladder -- "Probe/Lock" --> Strategy["JsonStrategy::call"]
        Strategy -- "HTTP Request" --> LLM["LLM API (OpenAI/Anthropic/etc)"]
    end

    LLM -- "JSON Response" --> Strategy
    Strategy -- "Result<Value, StrategyError>" --> Ladder
    Ladder -- "Result" --> LlmRenamer
    LlmRenamer -- "String (New Name)" --> Walker
```
Sources: [src/llm/renamer.rs:30-57](), [src/llm/ladder.rs:45-50]()

## Prompt Design

Humanify uses a two-part prompt structure (System and User) to guide the LLM toward generating high-quality identifier names.

### System Prompt
The system prompt establishes the LLM's persona and primary directive:
> "You are a senior software engineer reviewing minified or obfuscated JavaScript. Your job is to assign a single descriptive identifier name based on how the variable is used in the surrounding code. Return JSON only." [src/llm/renamer.rs:9]()

### User Prompt
The user prompt provides the specific context for the identifier being renamed. It includes the original name and a Markdown-fenced block of the surrounding code [src/llm/renamer.rs:36-38](). The prompt enforces several naming rules:
*   **Format**: `camelCase` for variables/functions, `PascalCase` for classes.
*   **Characters**: ASCII letters, digits, and underscores; must start with a letter/underscore.
*   **Constraints**: Avoid JavaScript reserved words.
*   **Identity**: If the current name is already meaningful, it should remain unchanged.

Sources: [src/llm/renamer.rs:9](), [src/llm/renamer.rs:36-38]()

## JSON Schema Enforcement

To ensure the LLM response is programmatically parseable, `LlmRenamer` defines a strict JSON schema that is passed to the `Ladder`. The schema requires an object with a single mandatory property: `name` [src/llm/renamer.rs:40-52]().

| Property | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `name` | `string` | minLength: 1, maxLength: 64 | The replacement identifier name. |

Sources: [src/llm/renamer.rs:40-52]()

## Fallback and Error Handling

`LlmRenamer` is designed to be resilient to LLM failures. If a call fails or returns invalid data, the system falls back to the original identifier name to ensure the code remains valid, even if it remains minified.

### Failure Scenarios

| Scenario | Logic | Result |
| :--- | :--- | :--- |
| **Empty Input** | Short-circuits before LLM call [src/llm/renamer.rs:32-34](). | Returns `""` |
| **Network/API Error** | Catches `Ladder` error and logs to stderr [src/llm/renamer.rs:74-77](). | Returns `original` |
| **Invalid JSON** | Response missing `name` key or `name` is not a string [src/llm/renamer.rs:66-72](). | Returns `original` |
| **Empty/Whitespace** | Trims response; if empty, rejects it [src/llm/renamer.rs:60-64](). | Returns `original` |

### The Ladder Mechanism

The `Ladder` manages multiple `JsonStrategy` implementations. It provides two main execution paths:
1.  **Probing**: When no strategy is "locked," it tries strategies in order. If one returns `NotSupported`, it is marked as `dead` and skipped in future calls [src/llm/ladder.rs:84-114]().
2.  **Locked Path**: Once a strategy succeeds, the `Ladder` "locks" to it for performance. If the locked strategy later fails with `NotSupported`, the lock is cleared and the ladder re-probes [src/llm/ladder.rs:51-77]().

```mermaid
stateDiagram-v2
    [*] --> Unlocked
    Unlocked --> Probing : call()
    Probing --> Locked : Strategy Succeeded
    Probing --> DeadSet : Strategy NotSupported
    Locked --> Locked : Success
    Locked --> Unlocked : NotSupported (Clear Lock)
    Probing --> TransientError : Network/Rate Limit
```
Sources: [src/llm/ladder.rs:45-121](), [src/llm/renamer.rs:58-78]()

---

