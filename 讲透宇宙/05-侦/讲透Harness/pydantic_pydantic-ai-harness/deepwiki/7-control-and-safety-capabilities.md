<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 7 Control and Safety Capabilities · fetched 2026-11-13 -->

# Control and Safety Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guardrails.md](docs/guardrails.md)
- [docs/spend.md](docs/spend.md)
- [integration_tests/redis/test_live_redis.py](integration_tests/redis/test_live_redis.py)
- [pydantic_ai_harness/guardrails/README.md](pydantic_ai_harness/guardrails/README.md)
- [pydantic_ai_harness/guardrails/_tool_guardrail.py](pydantic_ai_harness/guardrails/_tool_guardrail.py)
- [pydantic_ai_harness/guardrails/detectors.py](pydantic_ai_harness/guardrails/detectors.py)
- [pydantic_ai_harness/spend/README.md](pydantic_ai_harness/spend/README.md)
- [pydantic_ai_harness/spend/__init__.py](pydantic_ai_harness/spend/__init__.py)
- [pydantic_ai_harness/spend/_budget.py](pydantic_ai_harness/spend/_budget.py)
- [pydantic_ai_harness/spend/_capability.py](pydantic_ai_harness/spend/_capability.py)
- [pydantic_ai_harness/spend/_redis.py](pydantic_ai_harness/spend/_redis.py)
- [pydantic_ai_harness/spend/_snapshot.py](pydantic_ai_harness/spend/_snapshot.py)
- [pydantic_ai_harness/spend/_store.py](pydantic_ai_harness/spend/_store.py)
- [tests/guardrails/test_detectors.py](tests/guardrails/test_detectors.py)
- [tests/guardrails/test_tool_guardrail.py](tests/guardrails/test_tool_guardrail.py)
- [tests/spend/test_spend.py](tests/spend/test_spend.py)
- [tests/test_doc_snippets.py](tests/test_doc_snippets.py)

</details>



This section provides a high-level overview of the capabilities within `pydantic-ai-harness` that are designed to bound the agent's actions. These capabilities include guardrails to validate inputs, outputs, and tool calls, mechanisms to defend against prompt injection, and spend limits to control resource consumption. Each sub-topic is introduced briefly, with links to dedicated child pages for in-depth technical details.

## Guardrails

Guardrails provide a crucial layer of validation and control over the agent's interactions. The `pydantic-ai-harness` offers three primary guardrail capabilities: `InputGuardrail`, `OutputGuardrail`, and `ToolGuardrail`. These capabilities allow developers to define custom logic to inspect and potentially modify or block prompts before they reach the model, tool calls made by the model, and the final output returned to the user.

A guardrail operates by evaluating a value (e.g., a user prompt, a tool call, or a model output) and returning one of several outcomes: `allow`, `block`, `replace`, `retry`, or `approve`. For instance, an `InputGuardrail` can `block` a prompt containing sensitive information, preventing it from ever reaching the model, or `replace` specific patterns (like API keys) with redacted placeholders. `OutputGuardrail` can `block` or `replace` model responses that contain PII or other undesirable content. `ToolGuardrail` extends this control to the arguments of tool calls and their results, which is critical for managing untrusted content entering the agent loop.

Multiple guards can be chained together, with the verdict of one guard influencing the input to the next. For example, a redaction guard can clean a prompt before a keyword blocking guard inspects it. The framework also provides ready-made detectors for common concerns like secret masking and personal data redaction, found in `pydantic_ai_harness.guardrails.detectors` [pydantic_ai_harness/guardrails/README.md:106-107]().

For details, see [Guardrails](#7.1).

### Guardrail Verdict Flow

```mermaid
graph TD
    subgraph "Guardrail Evaluation"
        A[("Input/Output/Tool Content")] --> B{{"Guard Callable"}}
        B -- "Returns GuardrailResult" --> C{{"Verdict"}}
        C -- "allow" --> D[("Next Guard / Proceed")]
        C -- "block" --> E[("Stop Chain / Block Action")]
        C -- "replace" --> F[("Substituted Content")]
        F --> B
        C -- "retry" --> G[("Stop Chain / Retry Model")]
        C -- "approve" --> H[("Stop Chain / Approve Action")]
    end
```
Sources:
- [pydantic_ai_harness/guardrails/README.md:20-27]()
- [docs/guardrails.md:20-26]()

### Guardrail Capability Integration

```mermaid
graph TD
    subgraph "Agent Execution Flow"
        UserPrompt["User Prompt"] --> InputGuardrail["InputGuardrail"]
        InputGuardrail --> ModelRequest["Model Request"]
        ModelRequest --> Model["LLM Model"]
        Model --> ToolCall["Tool Call"]
        ToolCall --> ToolGuardrail["ToolGuardrail (on call)"]
        ToolGuardrail --> ToolExecution["Tool Execution"]
        ToolExecution --> ToolResult["Tool Result"]
        ToolResult --> ToolGuardrailResult["ToolGuardrail (on result)"]
        ToolGuardrailResult --> ModelResponse["Model Response"]
        ModelResponse --> OutputGuardrail["OutputGuardrail"]
        OutputGuardrail --> FinalOutput["Final Output to User"]
    end
```
Sources:
- [pydantic_ai_harness/guardrails/README.md:1-3]()
- [docs/guardrails.md:1-3]()
- [pydantic_ai_harness/guardrails/_tool_guardrail.py]()

## Prompt Injection Defender

The `PromptInjectionDefender` capability focuses on identifying and mitigating indirect prompt injection attempts, particularly those embedded within the results of local tool calls. When an agent executes a tool (e.g., reading a file, fetching a web page), the content returned by that tool might contain malicious instructions designed to manipulate the agent's behavior.

This capability classifies the risk level of tool results and can be configured to withhold high-risk content from the agent's context. This prevents the agent from being inadvertently steered by adversarial inputs. The configuration allows for setting thresholds and defining policies for how to handle detected injections.

For details, see [Prompt Injection Defender](#7.2).

## Spend Limits

The `SpendLimits` capability provides robust mechanisms for tracking and enforcing budgets on agent interactions with LLMs. Unlike `UsageLimits` in Pydantic AI, which caps usage for a single `run()`, `SpendLimits` extends this control to periods longer than a single run, across multiple worker processes, and with per-tenant or per-user partitioning [pydantic_ai_harness/spend/README.md:10-16]().

The core of this capability is the `Budget` class [pydantic_ai_harness/spend/_budget.py:67](), which defines a ceiling (in USD or tokens), a `window` (e.g., `run`, `conversation`, `day`, `month`, `total`), and an optional `scope` for partitioning. For example, a `Budget` can be set for a daily USD limit across an entire deployment or a per-tenant token limit [pydantic_ai_harness/spend/README.md:47-51](). The `SpendLimits` capability prices every model response using `ModelResponse.cost()` and adds it to the configured budgets, refusing subsequent requests if a budget is exhausted [pydantic_ai_harness/spend/README.md:18-20]().

The system guarantees that no request *starts* after a budget is exhausted, acting as a brake on runaway loops [pydantic_ai_harness/spend/README.md:80](). Spend data is stored using a `SpendStore` implementation, with `InMemorySpendStore` for in-process tracking and `RedisSpendStore` [pydantic_ai_harness/spend/__init__.py:12]() for shared, cross-process persistence [pydantic_ai_harness/spend/_capability.py:103-105](). The `BatchSpendStore` protocol [pydantic_ai_harness/spend/_store.py:119]() is designed for atomic updates across multiple budget windows.

For details, see [Spend Limits](#7.3).

### Spend Limits Architecture

```mermaid
graph TD
    A[("Agent.run()")] --> B{{"SpendLimits.before_model_request()"}}
    B -- "Check Budgets" --> C{{"SpendStore.get_many()"}}
    C -- "Budget Exceeded?" --> D{{"UsageLimitExceeded"}}
    D -- "Yes" --> E[("Stop Agent Run")]
    B -- "No" --> F{{"Model Request"}}
    F --> G{{"LLM Provider"}}
    G --> H{{"ModelResponse"}}
    H --> I{{"SpendLimits.wrap_model_request()"}}
    I -- "Price Response" --> J{{"ModelResponse.cost()"}}
    J --> K{{"SpendEntry (for each Budget)"}}
    K --> L{{"SpendStore.add_many()"}}
    L --> M{{"SpendRecordedEvent"}}
    M --> N[("Agent.on_event() Listener")]
    I --> O[("Continue Agent Run")]
```
Sources:
- [pydantic_ai_harness/spend/_capability.py:63-67]()
- [pydantic_ai_harness/spend/_store.py:119]()
- [pydantic_ai_harness/spend/README.md:18-20]()
- [pydantic_ai_harness/spend/README.md:97-102]()
- [tests/spend/test_spend.py:130-150]()

### Budget Configuration

```mermaid
classDiagram
    class SpendLimits {
        +Sequence~Budget~ budgets
        +SpendStore store
        +PriceFunc price
        +Literal~'zero', 'raise'~ on_unpriced
        +bool expose_tools
        +Callable~[], datetime~ clock
        +wrap_model_request()
        +before_model_request()
    }
    class Budget {
        +Decimal usd
        +int tokens
        +Window window
        +Callable~RunContext, str~ scope
        +float warn_at
        +str name
        +timedelta | Literal~'window default', 'forever'~ retain
    }
    class SpendStore {
        <<interface>>
        +get_many(keys: Sequence~str~) Mapping~str, Spent~
        +add_many(entries: Sequence~SpendEntry~) Mapping~str, Spent~
    }
    class InMemorySpendStore {
        +get_many()
        +add_many()
    }
    class RedisSpendStore {
        +get_many()
        +add_many()
    }
    class SpendEntry {
        +str key
        +Decimal usd
        +int tokens
        +int requests
        +int unpriced
        +timedelta ttl
        +str token
    }
    class Spent {
        +Decimal usd
        +int tokens
        +int requests
        +int unpriced_requests
    }

    SpendLimits "1" *-- "0..*" Budget : configures
    SpendLimits "1" *-- "1" SpendStore : uses
    SpendStore <|-- InMemorySpendStore
    SpendStore <|-- RedisSpendStore
    SpendStore "1" *-- "0..*" SpendEntry : manages
    SpendEntry "1" --> "1" Spent : accumulates
```
Sources:
- [pydantic_ai_harness/spend/_capability.py:100-154]()
- [pydantic_ai_harness/spend/_budget.py:90-121]()
- [pydantic_ai_harness/spend/_store.py:44-81]()
- [pydantic_ai_harness/spend/_store.py:119-137]()
- [pydantic_ai_harness/spend/_snapshot.py:40-55]()
- [pydantic_ai_harness/spend/_store.py:38-40]()
- [pydantic_ai_harness/spend/_redis.py:21-22]()

---

