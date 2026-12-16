<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · extra page Intent Parsing and CLI Contract · fetched 2026-11-19 -->

# Intent Parsing and CLI Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/llm/providers.go](internal/llm/providers.go)
- [internal/llm/providers_test.go](internal/llm/providers_test.go)
- [pages/src/content/docs/en/configuration.md](pages/src/content/docs/en/configuration.md)
- [pages/src/content/docs/ja/configuration.md](pages/src/content/docs/ja/configuration.md)
- [pages/src/content/docs/ko/configuration.md](pages/src/content/docs/ko/configuration.md)
- [pages/src/content/docs/ru/configuration.md](pages/src/content/docs/ru/configuration.md)
- [pages/src/content/docs/zh/configuration.md](pages/src/content/docs/zh/configuration.md)

</details>



## Purpose and Scope

This page details the implementation of the intent parsing pipeline (`acp/internal/intent`) and the shared command-line interface contracts (`acp/internal/contract`) within the experimental Agent Client Protocol (ACP) adapter module. It covers how natural-language prompts from client sessions are mapped into deterministic execution intents (review, scan, clarify, or reject), how the intent LLM model and protocol client are configured, and how the resulting CLI contract structures feed into the OCR orchestrator.

---

## 1. Natural-Language Prompt Pipeline (`acp/internal/intent`)

The intent parsing subsystem intercepts unstructured user input received via the ACP v1 protocol layer and resolves it into actionable review parameters without relying on open-ended general agent loops. The pipeline executes three primary phases: **Intent Classification**, **Clarification Generation**, and **Rejection Handling**.

```mermaid
graph TD
    UserPrompt["NaturalLanguageSpace"] --> ParseIntent["acp/internal/intent.ParseIntent"]
    ParseIntent --> DecisionEngine{"IntentType"}
    
    DecisionEngine -->|ReviewRequest| ReviewIntent["acp/internal/intent.ReviewIntent"]
    DecisionEngine -->|ScanRequest| ScanIntent["acp/internal/intent.ScanIntent"]
    DecisionEngine -->|AmbiguousPrompt| Clarify["acp/internal/intent.ClarifyRequest"]
    DecisionEngine -->|OutOfScope| Reject["acp/internal/intent.RejectResponse"]

    ReviewIntent --> ContractGen["acp/internal/contract.BuildCLIArgs"]
    ScanIntent --> ContractGen

    sub-graph "Code Entity Space"
        ParseIntent
        ReviewIntent
        ScanIntent
        Clarify
        Reject
        ContractGen
    end
```
Sources: [cmd/opencodereview/shared_flags.go:87-105]()

### Pipeline Stages
- **`ParseIntent`**: Analyzes the raw prompt string, inspecting workspace context, active git references, and user parameters [cmd/opencodereview/shared_flags.go:87-105](). It invokes a dedicated lightweight LLM call configured specifically for classification.
- **`Clarify`**: Triggered when parameters (such as `--from` and `--to` branch refs or target paths) are underspecified. It constructs a targeted questioning response back to the ACP client.
- **`Reject`**: Invoked when the requested task falls outside OCR's bounded scope (e.g., general code generation or refactoring requests).

Sources: [cmd/opencodereview/shared_flags.go:87-125]()

---

## 2. Intent LLM Model Configuration and Protocol Client

To maintain low latency and deterministic classification, the intent parsing client operates independently from the primary deep-review LLM runner. 

### Configuration Parameters
- **Model Selection**: Uses a fast, cost-effective model instance configured via the ACP environment context or fallback provider settings [internal/llm/providers.go:45-61]().
- **System Prompt Boundaries**: Injects rigid system instructions constraining the LLM output schema to strict JSON representations of `ReviewIntent`, `ScanIntent`, or `ClarifyRequest`.
- **Protocol Client Integration**: Manages retries, token budgeting, and timeout boundaries (defaulting to strict low-second thresholds) to ensure fast turnaround on initial user interaction.

```mermaid
graph LR
    PromptInput["UserInputText"] --> ProtocolClient["acp/internal/intent.ProtocolClient"]
    ProtocolClient --> LLMEndpoint["ConfiguredLLMEndpoint"]
    LLMEndpoint --> JSONParser["acp/internal/intent.ParseJSONResponse"]
    JSONParser --> StructuredOutput["acp/internal/contract.CLICommandSpec"]

    sub-graph "Code Entity Space"
        ProtocolClient
        JSONParser
        StructuredOutput
    end
```
Sources: [internal/llm/providers.go:45-61]()

Sources: [internal/llm/providers.go:45-61]()

---

## 3. CLI Contract Structures (`acp/internal/contract`)

The `contract` sub-package defines the serializable structures and argument-mapping functions shared between the intent parser, the adapter, and the OCR CLI orchestrator. These structures decouple the conversational ACP transport layer from the deterministic command-line execution flags required by `ocr review` and `ocr scan`.

### Core Contract Types
- **`CLICommandSpec`**: Represents the final resolved command parameters, mapping parsed intent fields directly to command-line flags (e.g., `--from`, `--to`, `--commit`, `--path`, `--format json`) [cmd/opencodereview/shared_flags.go:15-74]().
- **`ReviewSpec`**: Encapsulates workspace, branch range, or single-commit parameters.
- **`ScanSpec`**: Encapsulates directory enumeration rules and path filters for full-file audits.

```mermaid
graph TD
    ParsedIntent["acp/internal/intent.ReviewIntent"] --> MapContract["acp/internal/contract.ToCommandSpec"]
    MapContract --> SpecStruct["acp/internal/contract.CLICommandSpec"]
    
    SpecStruct -->|ArgsArray| ArgBuilder["BuildExecArguments"]
    ArgBuilder --> OCRBinary["ocr review / ocr scan CLI Process"]

    sub-graph "Code Entity Space"
        MapContract
        SpecStruct
        ArgBuilder
    end
```
Sources: [cmd/opencodereview/shared_flags.go:15-74]()

---

