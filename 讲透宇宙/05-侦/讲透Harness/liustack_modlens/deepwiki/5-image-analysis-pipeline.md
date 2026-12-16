<!-- source: DeepWiki mcp.deepwiki.com · repo liustack/modlens · page 5 Image Analysis Pipeline · fetched 2026-11-13 -->

# Image Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analyzer.test.ts](src/analyzer.test.ts)
- [src/analyzer.ts](src/analyzer.ts)

</details>



The image analysis pipeline is the core orchestration layer of ModLens. It transforms a raw input (path or URL) into a structured JSON representation of the image's content by coordinating input resolution, provider selection, secure execution environments, and schema validation.

The entry point for this pipeline is the `analyzeImage` function defined in `src/analyzer.ts`.

### Pipeline Overview

The pipeline follows a linear execution flow with built-in resilience via a provider failover chain:

```mermaid
graph TD
    subgraph "Input Processing"
        A["analyzeImage(options)"] --> B["resolveInput()"]
        B --> C["validateInputFile()"]
    end

    subgraph "Provider Orchestration"
        C --> D["providerChain() Selection"]
        D --> E["runProvider() Loop"]
    end

    subgraph "Execution & Validation"
        E --> F["Workdir Isolation"]
        F --> G["Subprocess / API Execution"]
        G --> H["missingSchemaFields() Validation"]
    end

    subgraph "Result Aggregation"
        H --> I{Success?}
        I -- "No" --> J["Record AnalyzeAttempt"]
        J --> E
        I -- "Yes" --> K["Return AnalyzeResult"]
        E -- "Exhausted" --> L["Throw Aggregate Error"]
    end

    style A stroke-width:2px
    style K stroke-width:2px
    style L stroke-width:2px
```
**Sources:** [src/analyzer.ts:70-170](), [src/analyzer.ts:173-228]()

---

### Input Resolution & Selection
The pipeline first normalizes the input using `resolveInput`, which distinguishes between `local` files (resolving relative paths and `file://` URIs) and `remote` sources (`https://` URLs).
*   **Provider Pinning:** If a specific provider is requested via `-p` or `--provider-bin`, the pipeline pins exactly one provider with no fallback [src/analyzer.ts:81-85]().
*   **Failover Chain:** By default, `providerChain()` dynamically builds a list of available providers based on the machine's configuration and the input type (e.g., some providers only support local files) [src/analyzer.ts:85-90]().

**Sources:** [src/analyzer.ts:71-90](), [src/analyzer.test.ts:9-30]()

---

### Execution Environment

ModLens prioritizes security and reliability when executing analysis, especially for providers that run as local subprocesses (like `antigravity-cli`).

| Feature | Description |
| :--- | :--- |
| **Workdir Isolation** | Every run creates a unique `mkdtemp` directory. For local images, a real copy of the file is placed in this directory to prevent side-channel attacks or accidental mutation of the original file. |
| **Subprocess Management** | Manages the lifecycle of provider binaries, including a `SIGTERM` to `SIGKILL` escalation path and a "drain window" to capture lingering pipe output. |
| **Timeouts** | A global `DEFAULT_TIMEOUT_MS` (180s) acts as a backstop, with a `KILL_GRACE_MS` (30s) allowing providers to self-terminate first. |

For more details on the security model and process lifecycle, see **[Workdir Isolation & Subprocess Management](#5.1)**.

**Sources:** [src/analyzer.ts:61-68](), [src/analyzer.test.ts:115-160]()

---

### Schema Validation & Failover

To ensure the AI agent receives predictable data, every provider's output is validated against the `VISION_RESULT_SCHEMA`.

1.  **Strict Validation:** Even if a provider exits successfully, its JSON output is passed to `missingSchemaFields`. If required fields (like `ocr`, `layout`, or `semantics`) are missing, the attempt is marked as a failure [src/analyzer.ts:221-228]().
2.  **Failover Logic:** If a provider fails (process error or schema mismatch), the pipeline catches the error, records a `AnalyzeAttempt`, and moves to the next provider in the chain [src/analyzer.ts:147-156]().
3.  **Aggregation:** The final `AnalyzeResult` contains a `meta` object documenting every attempt, including durations and specific error messages for failed hops [src/analyzer.ts:34-49]().

For the full specification of the output format, see **[Output Schema & Validation](#5.2)**.

**Sources:** [src/analyzer.ts:97-157](), [src/analyzer.test.ts:99-113](), [src/schema.ts:1-125]()

---

### Pipeline Entity Mapping

The following diagram maps high-level pipeline concepts to the specific TypeScript entities that implement them.

```mermaid
classDiagram
    class analyzeImage {
        <<Function>>
        +options: AnalyzeOptions
        +resolveInput()
        +providerChain()
    }

    class runProvider {
        <<Function>>
        +provider: VisionProvider
        +runCommand()
        +missingSchemaFields()
    }

    class VisionProvider {
        <<Interface>>
        +name: string
        +execute()
        +buildInvocation()
        +parseOutput()
    }

    class AnalyzeResult {
        <<Interface>>
        +image: string
        +provider: string
        +meta: AnalyzeMeta
    }

    analyzeImage ..> runProvider : calls in loop
    runProvider ..> VisionProvider : invokes
    runProvider ..> AnalyzeResult : produces
    analyzeImage ..> AnalyzeResult : returns
```
**Sources:** [src/analyzer.ts:16-49](), [src/providers/index.ts:12-25]()

---

