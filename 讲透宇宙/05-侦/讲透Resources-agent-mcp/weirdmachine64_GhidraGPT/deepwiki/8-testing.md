<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 8 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/ghidragpt/config/ConfigurationManagerTest.java](src/test/java/ghidragpt/config/ConfigurationManagerTest.java)
- [src/test/java/ghidragpt/utils/PromptBuilderTest.java](src/test/java/ghidragpt/utils/PromptBuilderTest.java)
- [src/test/java/ghidragpt/utils/ResponseParserTest.java](src/test/java/ghidragpt/utils/ResponseParserTest.java)

</details>



The GhidraGPT test suite is designed to validate core logic independent of the Ghidra environment. It focuses on configuration persistence, prompt engineering, and LLM response parsing. These unit tests ensure that the bridge between Ghidra's data structures and the LLM's text-based interface remains robust across changes.

## Test Suite Architecture

The testing framework utilizes **JUnit 5** to exercise three primary utility areas. Because GhidraGPT integrates with external APIs and local file systems, the tests employ strategies like `user.home` redirection and regex-based extraction to simulate real-world usage without side effects.

### Testing Component Overview

The following diagram maps the test classes to the functional areas of the codebase they validate.

**Test Coverage Mapping**
```mermaid
graph TD
    subgraph "Test Space"
        TM["ConfigurationManagerTest"]
        TP["PromptBuilderTest"]
        TR["ResponseParserTest"]
    end

    subgraph "Code Entity Space"
        CM["ghidragpt.config.ConfigurationManager"]
        PB["ghidragpt.utils.PromptBuilder"]
        RP["ghidragpt.utils.ResponseParser"]
    end

    TM -- "validates" --> CM
    TP -- "validates" --> PB
    TR -- "validates" --> RP

    CM -- "uses" --> PC["~/.ghidragpt/config.properties"]
    PB -- "outputs" --> PS["LLM Prompt String"]
    RP -- "processes" --> RS["LLM Response String"]
```
Sources: [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:1-21](), [src/test/java/ghidragpt/utils/PromptBuilderTest.java:1-10](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:1-14]()

---

## Configuration & Persistence

`ConfigurationManagerTest` ensures that sensitive data, such as API keys, is handled correctly and that the plugin identifies when it is ready for use. 

Key validation areas include:
*   **Isolation**: Uses `@TempDir` to redirect `user.home`, preventing tests from overwriting the user's actual `config.properties` [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:25-36]().
*   **Obfuscation**: Verifies that the XOR-based encryption allows for round-trips of complex strings, including Unicode and emojis [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:39-52]().
*   **State Validation**: Checks `isConfigured()` logic, which varies by provider (e.g., Ollama requires no key, while OpenAI does) [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:99-116]().

For details, see [ConfigurationManager Tests](#8.1).

Sources: [src/test/java/ghidragpt/config/ConfigurationManagerTest.java:21-117]()

---

## Utilities & Data Transformation

The utility tests focus on the "Natural Language Space" transformation—how Ghidra data becomes a prompt and how LLM text becomes structured data.

**Data Transformation Pipeline**
```mermaid
graph LR
    subgraph "Ghidra Entity Space"
        FN["Function Name"]
        DC["Decompiled Code"]
    end

    subgraph "Logic Space"
        PB["PromptBuilder"]
        RP["ResponseParser"]
    end

    subgraph "LLM Space"
        PR["Raw Prompt"]
        RE["Raw Response"]
    end

    FN & DC --> PB
    PB -- "build()" --> PR
    PR -- "External API" --> RE
    RE --> RP
    RP -- "extract" --> FN_NEW["New Function Code"]
```
Sources: [src/test/java/ghidragpt/utils/PromptBuilderTest.java:33-39](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:38-50]()

### Prompt Construction
`PromptBuilderTest` validates the fluent API used to construct LLM instructions. It ensures that sections like "Analysis Instructions" and "Notes" are formatted with consistent delimiters and that the factory method `createFunctionAnalysisPrompt` correctly embeds Ghidra function metadata [src/test/java/ghidragpt/utils/PromptBuilderTest.java:12-44]().

### Response Extraction
`ResponseParserTest` documents the tiered extraction strategy. It tests the parser's ability to find code within JSON fields (`code`, `rewritten_code`), Markdown code fences (e.g., ` ```java `), or as bare text fallbacks [src/test/java/ghidragpt/utils/ResponseParserTest.java:26-60](). It also validates the heuristic for `isSuccessfulResponse` by checking for negative keywords like "error" or "unable" [src/test/java/ghidragpt/utils/ResponseParserTest.java:94-102]().

For details, see [PromptBuilder & ResponseParser Tests](#8.2).

Sources: [src/test/java/ghidragpt/utils/PromptBuilderTest.java:10-45](), [src/test/java/ghidragpt/utils/ResponseParserTest.java:14-108]()

---

