<!-- source: DeepWiki mcp.deepwiki.com · repo superjack2050/1688-cli · page 5 JSON Output Contracts · fetched 2026-11-17 -->

# JSON Output Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/JSON_CONTRACTS.md](docs/JSON_CONTRACTS.md)
- [docs/generated/json-shapes.md](docs/generated/json-shapes.md)
- [src/io/output.ts](src/io/output.ts)
- [tests/output.test.ts](tests/output.test.ts)

</details>



The `1688-cli` provides stable, machine-readable JSON outputs designed for programmatic consumption by scripts, CI/CD pipelines, and AI agents. The system automatically switches to JSON output when `stdout` is not a TTY or when specific environment variables and flags are present.

### Overview of Output Mechanisms

The CLI utilizes a centralized `emit()` pipeline to ensure consistency across all commands. This pipeline handles TTY detection, dot-path filtering via `--get` and `--pick`, and envelope wrapping for robust error handling.

#### Logic Flow: Natural Language to Code Entity Space

The following diagram maps how user intent (flags and environment) translates into the internal state of the `src/io/output.ts` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I want JSON in my terminal'"]
        B["'I only need the price field'"]
        C["'I need a standard envelope'"]
        D["'I want indented output'"]
    end

    subgraph "Code Entity Space (src/io/output.ts)"
        A --> |"--json"| E["_forceJson = true"]
        B --> |"--get price"| F["_getPath = 'price'"]
        C --> |"--json-v2"| G["_jsonV2 = true"]
        D --> |"--pretty"| H["_pretty = true"]
        
        E --> I["isJson()"]
        G --> J["isJsonV2()"]
        F --> K["resolve()"]
        H --> L["stringify()"]
    end
```
**Sources:** [src/io/output.ts:19-27](), [src/io/output.ts:54-66](), [src/io/output.ts:68-74]()

---

### Global Output Flags

Every command in the CLI supports a standard set of output flags defined in the `OutputFlags` interface [src/io/output.ts:45-52]().

| Flag | Effect | Code Reference |
| :--- | :--- | :--- |
| `--json` | Forces JSON output even in a TTY. | [src/io/output.ts:132-133]() |
| `--pretty` | Indents JSON by 2 spaces for readability. | [src/io/output.ts:80-82]() |
| `--get <path>` | Prints a single field by dot-path (e.g., `offers[0].price`). | [src/io/output.ts:111-120]() |
| `--pick <paths>` | Returns a JSON object containing only requested comma-separated paths. | [src/io/output.ts:121-129]() |
| `--json-v2` | Wraps the result in a `CommandEnvelope` containing metadata. | [src/io/output.ts:130-131]() |

**Sources:** [docs/COMMANDS.md:179-186](), [src/io/output.ts:107-137]()

---

### The Command Envelope (v2)

For integration with AI agents (e.g., Claude Code), the `--json-v2` flag or `BB1688_JSON_V2=1` environment variable wraps all responses in a `CommandEnvelope<T>`. This ensures that even in failure states, the output is valid JSON with actionable error codes.

```mermaid
classDiagram
    class CommandEnvelope {
        +boolean ok
        +string cmd
        +string requestId
        +number durationMs
        +T data
        +ErrorObject error
        +string artifactDir
    }
    class ErrorObject {
        +string code
        +string message
        +Record details
    }
    CommandEnvelope --> ErrorObject : contains
```

**Sources:** [src/io/output.ts:29-43](), [src/io/output.ts:93-105](), [tests/output.test.ts:52-76]()

---

### Data Contracts by Domain

The CLI exposes complex data structures for sourcing, logistics, and account management. These are defined as TypeScript interfaces and summarized in the generated documentation.

*   **Sourcing:** `OfferResult` includes `priceTiers`, `skus`, and `attributes` [docs/generated/json-shapes.md:46-51]().
*   **Transactions:** `CartItem` [docs/generated/json-shapes.md:12]() and `CheckoutPrepareResult` [docs/generated/json-shapes.md:24]() provide granular pricing and shipping breakdowns.
*   **System:** `DaemonStatus` provides health metrics, browser state, and version matching information [docs/JSON_CONTRACTS.md:28-58]().

For a full list of shapes, see [Data Shapes by Command](#5.2).

---

### Detailed Documentation

For deeper technical implementation details and specific object schemas, refer to the child pages:

#### [Output System Internals](#5.1)
Covers the `emit()` pipeline, the dot-path `resolve()` logic with wildcard support, and how `process.stderr` is used for `info()` logs to keep `stdout` clean for JSON parsing.
*   **Key Files:** `src/io/output.ts`, `tests/output.test.ts`.

#### [Data Shapes by Command](#5.2)
A comprehensive reference of canonical JSON shapes for every command family, including `OfferResult`, `SupplierInspectResult`, `LogisticsTrace`, and `Conversation`.
*   **Key Files:** `docs/JSON_CONTRACTS.md`, `docs/generated/json-shapes.md`.

**Sources:** [docs/JSON_CONTRACTS.md:1-15](), [src/io/output.ts:139-141](), [src/io/output.ts:188-212]()

---

