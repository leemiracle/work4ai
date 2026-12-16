<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · extra page OpenAI Test Suite, Cassettes and Snapshots · fetched 2026-11-13 -->

# OpenAI Test Suite, Cassettes and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/fireworks/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/fireworks/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/groq/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/groq/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/mistralai/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/mistralai/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz](libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_image_generation_multi_turn.yaml.gz](libs/partners/openai/tests/cassettes/test_image_generation_multi_turn.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_image_generation_streaming.yaml.gz](libs/partners/openai/tests/cassettes/test_image_generation_streaming.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_mcp_builtin.yaml.gz](libs/partners/openai/tests/cassettes/test_mcp_builtin.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz](libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_reasoning.yaml.gz](libs/partners/openai/tests/cassettes/test_reasoning.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_stream_encrypted_reasoning.yaml.gz](libs/partners/openai/tests/cassettes/test_stream_encrypted_reasoning.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_stream_reasoning_summary.yaml.gz](libs/partners/openai/tests/cassettes/test_stream_reasoning_summary.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_web_search.yaml.gz](libs/partners/openai/tests/cassettes/test_web_search.yaml.gz)
- [libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py](libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py)
- [libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py](libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py)
- [libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py](libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py)
- [libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr](libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr)
- [libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr](libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr)
- [libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py](libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py)
- [libs/partners/xai/tests/unit_tests/__snapshots__/test_chat_models_standard.ambr](libs/partners/xai/tests/unit_tests/__snapshots__/test_chat_models_standard.ambr)

</details>



## Purpose and Scope
This page documents the testing architecture for the `langchain-openai` partner package located at `libs/partners/openai`. It covers the standardized conformance test suites integrated from `langchain-tests`, detailed unit and integration tests for both traditional Chat Completions and the newer OpenAI Responses API, responses streaming validation, VCR cassette usage for HTTP interaction mocking, and Syrupy snapshot testing for serialization and constructor mappings.

---

## 1. Standard Conformance Test Suites

The `langchain-openai` package validates its models against LangChain’s common testing interfaces through inheritance from `ChatModelIntegrationTests` (for full integration-level tests) and `ChatModelUnitTests` (for isolated unit testing). These test suites confirm compatibility with core LangChain features such as:

- Image and PDF input support
- JSON mode (structured prompts/responses)
- Support for Anthropic inputs
- Usage metadata reporting
- Streamed response handling
- Cache-read and reasoning output capabilities

### Key Test Classes

| Test Class               | Type         | Description                                             | Defined In |
|--------------------------|--------------|---------------------------------------------------------|------------|
| `TestOpenAIStandard`     | Integration  | Tests `ChatOpenAI` specifying the `gpt-4o-mini` model with capabilities enabled, such as image and cache reading inputs. | `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-24]()` |
| `TestOpenAIResponses`    | Integration  | Extends `TestOpenAIStandard` but uses the OpenAI Responses API via `"use_responses_api": True`. | `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py:16-24]()` |
| `TestAzureOpenAIStandard`| Integration  | Tests Azure-specific deployment configuration in `AzureChatOpenAI`. | `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:15-27]()` |
| `TestAzureOpenAIResponses`| Integration | Azure variant validating Responses API usage. | `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:41-54]()` |
| `TestOpenAIStandard` (Unit) | Unit      | Unit tests for `ChatOpenAI` covering environment variable mapping, serialization, and parameter defaults without network calls. | `[libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py:9-19]()` |

### Diagram: Test Class Inheritance Hierarchy (Natural Language to Code Entity Space)

```mermaid
graph TD
    A["Standard Conformance Suite"] --> B["ChatModelIntegrationTests"]
    A2["Unit Conformance Suite"] --> B2["ChatModelUnitTests"]
    
    B --> C["TestOpenAIStandard<br/>libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py"]
    B --> D["TestAzureOpenAIStandard<br/>libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py"]
    
    C --> E["TestOpenAIResponses<br/>libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py"]
    D --> F["TestAzureOpenAIResponses<br/>libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py"]
    
    B2 --> G["TestOpenAIStandard<br/>libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py"]
```

Sources: `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-24]`, `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py:16-24]`, `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:15-54]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py:9-19]`

---

## 2. Responses API and Streaming Test Architecture

The OpenAI Responses API exposes a streaming interface with granular server-sent events delivering partial outputs, reasoning steps, usage data, and final completions. LangChain’s partner package models (`ChatOpenAI`) process this complex event stream into LangChain-compatible message chunks. Testing this processing pipeline involves:

- A complete mock event stream fixture array `responses_stream` with various event types including `ResponseCreatedEvent`, `ResponseInProgressEvent`, `ResponseOutputItemAddedEvent`, and multiple reasoning summary delta events `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:63-125]()`.
- The key transformation function `_convert_responses_chunk_to_generation_chunk` converts each raw Responses API chunk to a LangChain `AIMessageChunk` or `BaseMessageChunk` to represent incremental message parts `[libs/partners/openai/chat_models/base.py]()`.
- Validation of the event stream structure and lifecycle is asserted using utility `assert_valid_event_stream` to ensure consistency and correct event sequencing `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:10]()`.
- Mock async/sync context managers enable simulated streaming behavior in unit tests `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:56-59]()`.

### Diagram: Responses Streaming Event Processing Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    A["OpenAI Responses API Event Stream<br/>responses_stream"] --> B["ResponseCreatedEvent / ResponseInProgressEvent"]
    A --> C["ResponseOutputItemAddedEvent"]
    A --> D["ResponseReasoningSummaryTextDeltaEvent"]
    A --> E["ResponseTextDeltaEvent"]
    
    B --> F["_convert_responses_chunk_to_generation_chunk<br/>libs/partners/openai/chat_models/base.py"]
    C --> F
    D --> F
    E --> F
    
    F --> G["AIMessageChunk / BaseMessageChunk<br/>langchain_core.messages"]
    G --> H["assert_valid_event_stream<br/>langchain_tests.utils.stream_lifecycle"]
```

Sources: `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:11-33]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:53-55]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:63-125]`

---

## 3. VCR Cassettes and Network Mocking

Integration tests engage with the OpenAI API live by default but can record and replay via VCR cassettes to economize test runs and avoid API rate limits or instabilities.

- The boolean property `enable_vcr_tests` in test classes controls VCR usage, returning `True` in most LangChain OpenAI integration tests `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:59-60]()`.
- Recorded cassettes are gzipped YAML files located in the `libs/partners/openai/tests/cassettes` directory. These files store HTTP request and response pairs that allow test replay.
- Example cassettes:
  - `test_code_interpreter.yaml.gz`: Contains interactions for code interpreter scenarios `[libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz:1-23]()`.
  - `test_mcp_builtin_zdr.yaml.gz`: Contains complex multi-turn reasoning interactions `[libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz]()`.
- Such cassettes ensure that tests are deterministic and do not depend on network connectivity or fluctuating API states.

### Diagram: Network Mocking Flow with VCR Cassettes

```mermaid
graph TD
    T["Integration Test<br/>TestOpenAIStandard"] -->|HTTP| O["OpenAI API Server"]
    T -->|Records/Replays| VCR["VCR Manager<br/>libs/partners/openai/tests/cassettes/*.yaml.gz"]
    O -->|HTTP Response| T
    VCR -->|Provides Recorded Response| T
```

Sources: `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:59-60]`, `[libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz:1-23]`, `[libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz]()`

---

## 4. Syrupy Snapshots (`.ambr`)

To ensure backward-compatible serialization and config schema stability, the tests use Syrupy snapshotting to capture precise dictionary representations of model constructors and serialized objects. This includes:

- Capturing serialized constructor configs like model name, tokens, API keys (mocked secret references), endpoints, and streaming settings.
- Verification that subsequent serialization or deserialization changes do not break compatibility without explicit update.
- Snapshots are saved as `.ambr` files in `libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/`.

### Example Files

| Snapshot File                                                | Purpose                                  | Defined In |
|--------------------------------------------------------------|------------------------------------------|------------|
| `test_base_standard.ambr`                                    | Serializes `ChatOpenAI` default constructor output | `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr:1-31]()` |
| `test_azure_standard.ambr`                                   | Serializes `AzureChatOpenAI` constructor config | `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr:1-37]()` |
| `test_responses_standard.ambr`                              | Captures `ChatOpenAI` constructor with Responses API enabled | `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_responses_standard.ambr]()` |

These snapshots play a critical role in the CI pipeline to automatically detect unintended changes in external API config mapping or serialized structure.

Sources: `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr:1-31]`, `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr:1-37]`, `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_responses_standard.ambr]()`

---

## Summary Diagram: LangChain Test Structure and OpenAI Partner Integration

```mermaid
flowchart LR
    NL["Natural Language Tests"]
    CI["ChatModelIntegrationTests"]
    CU["ChatModelUnitTests"]
    M["Models"]
    S["Streaming"]
    VCR["VCR Cassettes"]
    SNAP["Syrupy Snapshots"]
    RESP["OpenAI Responses API"]
    CC["Chat Completions API"]
    OPENAI["libs/partners/openai"]

    NL --> CI
    NL --> CU

    CI --> M
    CU --> M

    M --> CC["ChatOpenAI, AzureChatOpenAI"]
    M --> RESP

    RESP --> S["_convert_responses_chunk_to_generation_chunk"]

    CI --> VCR
    CU --> SNAP

    OPENAI --> CI
    OPENAI --> CU
    OPENAI --> VCR
    OPENAI --> SNAP
    OPENAI --> RESP
```

Sources: `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-75]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:1-125]`

---

## References

- `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-75]()`
- `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py:16-89]()`
- `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:15-54]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:1-125]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py:9-19]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_standard.py]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr:1-31]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr:1-37]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_responses_standard.ambr]()`
- `[libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz:1-23]()`
- `[libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz]()`

---

