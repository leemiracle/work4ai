<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · extra page Tool Calls and Output Parsing · fetched 2026-11-19 -->

# Tool Calls and Output Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exo/worker/engines/mlx/models/inkling/reasoning.py](src/exo/worker/engines/mlx/models/inkling/reasoning.py)
- [src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py](src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py)
- [src/exo/worker/runner/llm_inference/model_output_parsers.py](src/exo/worker/runner/llm_inference/model_output_parsers.py)
- [src/exo/worker/runner/llm_inference/tool_parsers.py](src/exo/worker/runner/llm_inference/tool_parsers.py)
- [src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py](src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py)
- [src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py](src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py)
- [src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py](src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py)
- [src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py](src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py)

</details>



This page covers the model output parsing and tool-call parsing mechanisms in `exo`, detailing how raw model token streams are translated into structured text chunks, reasoning/thinking tokens, and typed tool calls. It examines family-specific parser registration, argument schema coercion, finish reason handling, and streaming Server-Sent Events (SSE) semantics across architectures like GPT-OSS, DeepSeek (DSML), and Inkling.

## 1. Model Output Parsers and Core Data Flow

The runner output pipeline intercepts raw generation responses from MLX inference engines and passes them through a series of generators that handle thinking blocks, tool calls, reasoning token counting, and chunk mapping. 

The primary entry point is `apply_all_parsers` in `src/exo/worker/runner/llm_inference/model_output_parsers.py` [src/exo/worker/runner/llm_inference/model_output_parsers.py:54-103](). It inspects the model architecture via `architecture_for_model_class` [src/exo/worker/runner/llm_inference/model_output_parsers.py:15-66]() to locate a registered family-specific output parser. If a family-specific parser matches the model ID and prompt, it processes the generator; otherwise, it falls back to standard thinking tag detection and generic tool parsing [src/exo/worker/runner/llm_inference/model_output_parsers.py:68-99]().

```mermaid
graph TD
    A["RawTokenStream"] --> B["apply_all_parsers"]
    B --> C["FamilyOutputParser / parse_thinking_models"]
    C --> D["count_reasoning_tokens"]
    D --> E["map_responses_to_chunks"]
    E --> F["TokenChunk / ToolCallChunk / ErrorChunk"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `src/exo/worker/runner/llm_inference/model_output_parsers.py:54-103`*

Reasoning tokens are tracked dynamically by `count_reasoning_tokens`, which increments a counter whenever `is_thinking=True` and patches the completion token details on the final response usage metadata [src/exo/worker/runner/llm_inference/model_output_parsers.py:28-51](). `map_responses_to_chunks` then converts internal responses (`GenerationResponse` or `ToolCallResponse`) into API-compatible chunks (`TokenChunk`, `ToolCallChunk`, or `ErrorChunk`) [src/exo/worker/runner/llm_inference/model_output_parsers.py:121-158]().

Sources: `src/exo/worker/runner/llm_inference/model_output_parsers.py:1-188`

---

## 2. Tool Call Parsing and Schema Coercion

Tool parsers are defined by the `ToolParser` dataclass in `src/exo/worker/runner/llm_inference/tool_parsers.py`, which encapsulates start and end delimiters alongside an inner parser function [src/exo/worker/runner/llm_inference/tool_parsers.py:9-27](). 

When a model invokes a tool, the extracted arguments are frequently produced as raw strings or unstructured JSON. To ensure strict compliance with client expectations, `exo` implements robust schema coercion via `_coerce_tool_arg_with_schema` [src/exo/worker/runner/llm_inference/tool_parsers.py:49-147]():
- **Objects and Arrays**: JSON strings are parsed and recursively coerced against property schemas [src/exo/worker/runner/llm_inference/tool_parsers.py:67-107]().
- **Primitive Types**: Integers, numbers, booleans, and strings are coerced from string representations or float-encoded integers to match the expected JSON schema types [src/exo/worker/runner/llm_inference/tool_parsers.py:108-146]().
- **Fallbacks**: If a tool call is malformed, unclosed at generation termination, or fails parsing, `exo` gracefully yields the raw text rather than crashing the request, ensuring the client receives the model's textual output [src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py:69-107, test_parse_tool_calls.py:175-178]().

```mermaid
graph TD
    Sub["NaturalLanguageSpace"] -->|"ModelToolCallText"| TP["ToolParser.parse"]
    TP --> Coerce["_coerce_tool_arg_with_schema"]
    Coerce --> Schema["JSONSchemaValidation"]
    Schema -->|"CoercedToolCallItem"| Code["CodeEntitySpace"]

    style Sub fill:#none,stroke:#333,stroke-width:2px
    style TP fill:#none,stroke:#333,stroke-width:2px
    style Coerce fill:#none,stroke:#333,stroke-width:2px
    style Schema fill:#none,stroke:#333,stroke-width:2px
    style Code fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `src/exo/worker/runner/llm_inference/tool_parsers.py:9-188`, `src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py:69-178`*

Sources: `src/exo/worker/runner/llm_inference/tool_parsers.py:1-283`, `src/exo/worker/tests/unittests/test_runner/test_parse_tool_calls.py:1-180`

---

## 3. Per-Family Output Parsers and Formats

Different model families use distinct formatting for reasoning blocks and tool calls. `exo` registers specialized parsers per architecture:

- **GPT-OSS / Harmony Format**: Handles recipient placements (e.g., `<|channel|>commentary to=functions.X ... <|message|>`) and analysis-then-tool-call sequences, ensuring thinking tokens are routed correctly with `is_thinking=True` [src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py:28-186]().
- **DeepSeek DSML (DeepSeek Structured Model Language)**: Parses custom invocation tags (e.g., `<|DSML|>` markers, `<invoke name="...">`, and parameter blocks) even when tokens are split unpredictably across chunks [src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py:144-191]().
- **Inkling**: Parses special tokens marking reasoning (`CONTENT_THINKING`), text (`CONTENT_TEXT`), and tool invocations (`INVOKE_TOOL_JSON`) with typed argument decoding [src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py:127-202]().

```mermaid
graph TD
    ModelReg["ModelFamilyRegistry"] -->|ArchitectureMatch| ParserSel{Parser Selection}
    ParserSel -->|GPT-OSS| GPT["parse_gpt_oss"]
    ParserSel -->|DeepSeek| DS["parse_deepseek_v32 / parse_deepseek_v4"]
    ParserSel -->|Inkling| Ink["parse_inkling"]
    ParserSel -->|Generic| Gen["ToolParser / parse_tool_calls"]

    style ModelReg fill:#none,stroke:#333,stroke-width:2px
    style ParserSel fill:#none,stroke:#333,stroke-width:2px
    style GPT fill:#none,stroke:#333,stroke-width:2px
    style DS fill:#none,stroke:#333,stroke-width:2px
    style Ink fill:#none,stroke:#333,stroke-width:2px
    style Gen fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `src/exo/worker/runner/llm_inference/model_output_parsers.py:54-103`, `src/exo/worker/engines/mlx/models/deepseek_v3/parser.py:18`*

Sources: `src/exo/worker/tests/unittests/test_runner/test_parse_gpt_oss.py:1-201`, `src/exo/worker/tests/unittests/test_runner/test_dsml_e2e.py:1-191`, `src/exo/worker/engines/mlx/models/inkling/tests/test_inkling_format.py:1-259`

---

## 4. Finish Reasons and SSE Semantics

Streaming responses over Server-Sent Events (SSE) require precise coordination between finish reasons and parser state buffers. When a model finishes generating (`finish_reason="stop"`), parsers like DeepSeek DSML or GPT-OSS must flush any buffered prefix or unclosed tool call blocks immediately rather than hanging the chunk stream [src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py:77-119]().

As verified in `TestDeepSeekV32FinishReason`, receiving a `finish_reason` mid-block or at the end of a complete DSML invocation correctly triggers block completion and yields a `ToolCallResponse` or finalized `TokenChunk` with the appropriate stop status before closing the SSE stream [src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py:92-163]().

Sources: `src/exo/worker/tests/unittests/test_runner/test_finish_reason_sse.py:1-675`

---

