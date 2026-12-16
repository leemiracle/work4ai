<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · extra page Tool Calling and Reasoning Parsers · fetched 2026-11-19 -->

# Tool Calling and Reasoning Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/llm/api_server_tools.md](docs/en/llm/api_server_tools.md)
- [docs/zh_cn/llm/api_server_tools.md](docs/zh_cn/llm/api_server_tools.md)
- [lmdeploy/_guided_decoding.py](lmdeploy/_guided_decoding.py)
- [lmdeploy/pytorch/engine/guided_process.py](lmdeploy/pytorch/engine/guided_process.py)
- [lmdeploy/pytorch/models/qwen3_5_mtp.py](lmdeploy/pytorch/models/qwen3_5_mtp.py)
- [lmdeploy/pytorch/spec_decode/__init__.py](lmdeploy/pytorch/spec_decode/__init__.py)
- [lmdeploy/pytorch/spec_decode/guided_spec_helper.py](lmdeploy/pytorch/spec_decode/guided_spec_helper.py)
- [lmdeploy/pytorch/spec_decode/proposers/base.py](lmdeploy/pytorch/spec_decode/proposers/base.py)
- [lmdeploy/pytorch/spec_decode/proposers/eagle3.py](lmdeploy/pytorch/spec_decode/proposers/eagle3.py)
- [lmdeploy/serve/anthropic/endpoints/validation.py](lmdeploy/serve/anthropic/endpoints/validation.py)
- [lmdeploy/serve/parsers/_openai_harmony.py](lmdeploy/serve/parsers/_openai_harmony.py)
- [lmdeploy/serve/parsers/response_parser.py](lmdeploy/serve/parsers/response_parser.py)
- [lmdeploy/serve/parsers/tool_parser/glm47_tool_parser.py](lmdeploy/serve/parsers/tool_parser/glm47_tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/internlm2_tool_parser.py](lmdeploy/serve/parsers/tool_parser/internlm2_tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/llama3_tool_parser.py](lmdeploy/serve/parsers/tool_parser/llama3_tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/qwen3coder_tool_parser.py](lmdeploy/serve/parsers/tool_parser/qwen3coder_tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/tool_parser.py](lmdeploy/serve/parsers/tool_parser/tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/xml_tool_parser.py](lmdeploy/serve/parsers/tool_parser/xml_tool_parser.py)
- [lmdeploy/turbomind/tokenizer_info.py](lmdeploy/turbomind/tokenizer_info.py)
- [lmdeploy/vl/model/qwen3_5.py](lmdeploy/vl/model/qwen3_5.py)
- [src/turbomind/generation/CMakeLists.txt](src/turbomind/generation/CMakeLists.txt)
- [src/turbomind/generation/generation.cc](src/turbomind/generation/generation.cc)
- [src/turbomind/generation/guided_decoding.cc](src/turbomind/generation/guided_decoding.cc)
- [src/turbomind/generation/guided_decoding.h](src/turbomind/generation/guided_decoding.h)
- [src/turbomind/generation/logits_processor.cc](src/turbomind/generation/logits_processor.cc)
- [src/turbomind/generation/sampling.cc](src/turbomind/generation/sampling.cc)
- [src/turbomind/generation/stop_criteria.cc](src/turbomind/generation/stop_criteria.cc)
- [src/turbomind/python/xgrammar_bind.cpp](src/turbomind/python/xgrammar_bind.cpp)
- [tests/pytorch/spec_decode/test_guided_spec_decode.py](tests/pytorch/spec_decode/test_guided_spec_decode.py)
- [tests/test_lmdeploy/serve/openai/chat_completions/test_arguments_validation.py](tests/test_lmdeploy/serve/openai/chat_completions/test_arguments_validation.py)
- [tests/test_lmdeploy/serve/openai/chat_completions/test_delta_tool_call_id.py](tests/test_lmdeploy/serve/openai/chat_completions/test_delta_tool_call_id.py)
- [tests/test_lmdeploy/serve/parsers/test_deepseek_v3_parser.py](tests/test_lmdeploy/serve/parsers/test_deepseek_v3_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_glm47_parser.py](tests/test_lmdeploy/serve/parsers/test_glm47_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_gpt_oss_parser.py](tests/test_lmdeploy/serve/parsers/test_gpt_oss_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_interns1_parser.py](tests/test_lmdeploy/serve/parsers/test_interns1_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_llama3_parser.py](tests/test_lmdeploy/serve/parsers/test_llama3_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_qwen3_5_parser.py](tests/test_lmdeploy/serve/parsers/test_qwen3_5_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_qwen3_parser.py](tests/test_lmdeploy/serve/parsers/test_qwen3_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_required_tool_choice.py](tests/test_lmdeploy/serve/parsers/test_required_tool_choice.py)
- [tests/test_lmdeploy/test_grammar.py](tests/test_lmdeploy/test_grammar.py)

</details>



This section (4.2.1) documents the **Tool Calling and Reasoning Parsers** subsystem within LMDeploy's OpenAI-compatible API server. This subsystem is responsible for parsing model-generated outputs into structured tool call invocations and reasoning content. It encompasses a **response parser framework** with support for multiple per-model tool-call parsers (e.g., Qwen3-Coder, GLM4.7, Llama3, InternLM2, XML, Harmony), **reasoning parsers**, and integration with **guided/structured decoding** to constrain and structure generation outputs.

---

## 1. Purpose and Scope

LMDeploy supports interaction with deployed large language models (LLMs) via OpenAI-compatible chat completions APIs. Many modern LLM-based applications require the assistant to invoke external tools/functions with structured arguments as part of its response. The **Tool Calling and Reasoning Parsers** interpret the model’s streamed text output to:

- Extract **tool calls**, including function names and their typed arguments.
- Separate **reasoning tokens/content** from tool call tokens.
- Support token-by-token parsing for streaming APIs.
- Provide per-model parsers for different tool call serialization formats.
- Enforce **structured output constraints** via guided decoding integration.

This subsystem is a key enabler for LMDeploy's tool-calling capabilities, where the helper parsers produce structured data consumed upstream by the API server and downstream by external tool execution components.

---

## 2. Response Parser Framework Overview

At the core, LMDeploy provides a **unified streaming response parser interface** via the `ResponseParser` base class to:

- Interpret the streaming token deltas output by the model.
- Parse those tokens into discrete structured components: text content, tool calls, and reasoning.
- Support per-model parsing logic by registering **tool parsers** and **reasoning parsers**.

### Key Class: `ResponseParser`  
Defined in `lmdeploy/serve/parsers/response_parser.py` [lmdeploy/serve/parsers/response_parser.py:157-181](), this abstract class declares methods and properties:

- **`stream_chunk(delta_text, delta_token_ids, **kwargs)`** (abstract):  
  Parses one chunk of streamed tokens, returning a list of `(DeltaMessage, bool)` tuples, where `DeltaMessage` encapsulates the parsed data and bool signals tool emission.

- **Class-level properties** such as `supports_required_tool_choice` and `reasoning_tokens`.

- **`set_parsers(reasoning_parser_name, tool_parser_name, tokenizer)`**: Setup method to configure the reasoning and tool parsing strategies. 

- Internal utilities for normalizing requests to ensure tool call arguments are parsed from JSON strings to dicts to enable template rendering.

### Parser Registries

- **`ResponseParserManager`**: A registry managing available response parser implementations, allowing model-specific parser selection.

- Tool parsers and reasoning parsers are similarly registered through their own registries `ToolParserManager` and `ReasoningParserManager` respectively.

### Data Flow

1. The API server receives client chat requests containing tool definitions and prompt messages.
2. The request is normalized to convert tool call arguments JSON strings into dictionaries.
3. The appropriate response parser class is instantiated based on model/configuration.
4. During model decoding, `stream_chunk()` is called with token deltas.
5. The parser emits structured parsed deltas, including the detection of tool call boundaries and arguments.
6. Parsed tool call data is attached to response messages which the API server returns to clients.

---

## 3. Per-Model Tool Call Parsers

LMDeploy supports various tool call formats depending on the model family, as different models encode tool calls into text differently. Each **tool parser** subclass encapsulates parsing rules for tool call detection, token boundary handling, and argument extraction.

### Base Tool Parser: `ToolParser`  
Defined in `lmdeploy/serve/parsers/tool_parser/tool_parser.py` [lmdeploy/serve/parsers/tool_parser/tool_parser.py:72-167](), the `ToolParser` provides:

- Parsing states for streaming recognition of tool call blocks.
- Methods for adjusting request payload tools before rendering with tools filtered and normalized.
- Support for tool call open/close tags with `get_tool_open_tag()` and `get_tool_close_tag()` (to be implemented by subclasses).
- Tracking call IDs, function names, and argument chunks during parsing.
- Handling streaming argument accumulation and tool block finalization.

### Registered Per-Model Tool Parsers

- **Qwen3-Coder Parser**: Parses Qwen3.5 style tool calls with coder tag blocks.
- **GLM 4.7 Parser**: Uses XML-like tags for argument keys and values with `<tool_call>`, `<arg_key>`, `<arg_value>` tags.  
  Implemented as subclass `Glm47ToolParser` extending `XmlToolParser` [lmdeploy/serve/parsers/tool_parser/glm47_tool_parser.py:10-73]().

- **Llama3 Parser**: Supports built-in Llama3 tool call formats.
- **InternLM2 Parser**: Handles InternLM2-style tool call serialization.
- **XML Tool Parser**: General XML tag based tool parser for formats like GLM.
- **Harmony Parser (GPT-OSS)**: For GPT-OSS models via Harmony grammar parsing; tightly integrated with `StreamableParser` from the `openai_harmony` package. See next section.

Each parser is registered in `ToolParserManager` with a unique key and selected for the request model.

---

## 4. Reasoning Parsers

Models may emit reasoning tokens that explain their thought process before or between tool calls. These are parsed separately by **reasoning parsers**, which extract and accumulate textual reasoning segments distinct from actual tool calls.

- Reasoning parsers cooperate with tool parsers inside the overall `ResponseParser` to emit separate streams of reasoning content and tool call content.
- They also support the `required_tool_choice` mechanism to enforce tool use during response generation.

These parsers are registered in `ReasoningParserManager` and selected similarly to tool parsers for each request/model.

---

## 5. GPT-OSS Harmony Parser: Integration with openai_harmony

Special support exists for the Harmony parser used for GPT-OSS's Harmony format:

- Defined in `lmdeploy/serve/parsers/_openai_harmony.py` [lmdeploy/serve/parsers/_openai_harmony.py:40-158]() under the class `GptOssResponseParser`.
- Uses `StreamableParser` from `openai_harmony` and Harmony tokenizer.
- Implements a streaming parser that extracts channel-tagged segments (e.g., `analysis`, `commentary`, `final`) into structured tool calls and reasoning.
- Supports complex tool choice logic and fallback grammar injections.
- Injects xgrammar-compatible structural tags in requests to restrict decoding to valid tool calls and structured outputs.
- Interacts with the `tool_choice` field to filter or enforce tool calls.

---

## 6. Guided / Structured Decoding Integration

LMDeploy integrates **guidance** to constrain the decoding space during generation for structured outputs, including tool calls with tightly defined schemas.

### Core Guided Decoding Manager

- Implemented in `lmdeploy/pytorch/engine/guided_process.py` in the `GuidedDecodingManager` class [lmdeploy/pytorch/engine/guided_process.py:14-101]().
- Uses the `xgrammar` library (`xgrammar.GrammarCompiler` and `GrammarMatcher`) to compile response format schemas into token-level constraints.
- Manages per-session and per-sequence grammar processors, caching compiled grammars keyed by session and sequence IDs.
- Methods to allocate and fill token bitmask constraints, accept tokens for state updates, check for termination of grammar matches, and apply masks to logits during sampling.
- Supports vocabulary adaptations for certain tokenizers (e.g., InternS1Tokenizer).
- Facilitates batched processing of grammars across multiple sessions.

### TurboMind Backend Guided Decoding

- The TurboMind C++ backend implements guided decoding with `GuidedDecoding` class in `src/turbomind/generation/guided_decoding.cc` [src/turbomind/generation/guided_decoding.cc:10-143]().
- It manages device buffers for bitmasks, hosts communication groups, synchronizes smoothly with generation steps, and applies token bitmasks to logits for enforcing structured generation.
- Matches the per-request grammars with instances of `xgrammar::GrammarMatcher`.

The synergy between the response parsers and guided decoding components ensures that when `tool_choice="required"` or when non-text `response_format` constraints are specified, model decoding is constrained to valid tool call formats, improving correctness and user experience.

---

## 7. Data Flow Summary Diagram

```mermaid
flowchart TD
  NL[/"Natural Language Space: Model-generated Tokens"/]

  subgraph ResponseParserFramework["ResponseParser Framework"]
    direction TB
    RP[ResponseParser]
    TP[ToolParser (per-model)]
    RPn[ReasoningParser]
  end

  subgraph GuidedDecoding["Guided / Structured Decoding"]
    GD[GuidedDecodingManager]
    XG[xgrammar GrammarCompiler & Matcher]
    TM[TurboMind GuidedDecoding C++]
  end

  ModelOutput--"stream_chunk(delta_text,deltas)"-->RP
  RP--"invoke"-->TP
  RP--"invoke"-->RPn
  RP--"emit parsed ToolCalls & Reasoning"-->APIResponse

  subgraph API_Server["OpenAI-compatible API Server"]
  APIResponse[Structured Response]
  end

  RP--"responds with reasoning_content, tool_calls, text_content"-->APIResponse

  APIRequest-->"normalized request with tools and tool_choice"-->RP

  APIRequest--"response_format with structural_tag / tool_choice='required'"-->GD
  GD--"compile grammars, fill bitmasks"-->XG
  GD--"apply token constraints to logits"-->TM

  style NL fill:#fff,stroke:#000,stroke-width:1px
  style ResponseParserFramework fill:#eee,stroke:#000,stroke-width:1px
  style GuidedDecoding fill:#eee,stroke:#000,stroke-width:1px
  style API_Server fill:#def,stroke:#000,stroke-width:1px
```

---

## 8. Mapping Model Names to Code Entities

```mermaid
graph LR
  Qwen3_Coder["Qwen3-Coder ToolParser\n(lmdeploy.serve.parsers.tool_parser.qwen3coder_tool_parser.Qwen3CoderToolParser)"]
  GLM47["GLM4.7 ToolParser\n(lmdeploy.serve.parsers.tool_parser.glm47_tool_parser.Glm47ToolParser)"]
  Llama3["Llama3 ToolParser\n(lmdeploy.serve.parsers.tool_parser.llama3_tool_parser.Llama3ToolParser)"]
  InternLM2["InternLM2 ToolParser\n(lmdeploy.serve.parsers.tool_parser.internlm2_tool_parser.InternLM2ToolParser)"]
  XML["XML ToolParser\n(lmdeploy.serve.parsers.tool_parser.xml_tool_parser.XmlToolParser)"]
  Harmony["Harmony Parser\n(lmdeploy.serve.parsers._openai_harmony.GptOssResponseParser)"]

  Qwen3_Coder --> ToolParserManager["ToolParserManager Registry"]
  GLM47 --> ToolParserManager
  Llama3 --> ToolParserManager
  InternLM2 --> ToolParserManager
  XML --> ToolParserManager

  Harmony --> ResponseParserManager["ResponseParserManager Registry"]
  ResponseParserManager --> API_Server["OpenAI-compatible API Server (lmdeploy.serve.api_server endpoints)"]

  subgraph "Model families"
    Qwen3_Coder
    GLM47
    Llama3
    InternLM2
    XML
    Harmony
  end

  classDef modelParser fill:#ddd,stroke:#333,stroke-width:1px,font-size:12px
  class Qwen3_Coder,GLM47,Llama3,InternLM2,XML,Harmony modelParser
```

---

## 9. Key Functions and Classes

| Component                | Location                                      | Description                                           |
|--------------------------|-----------------------------------------------|-------------------------------------------------------|
| `ResponseParser`         | `lmdeploy/serve/parsers/response_parser.py:157-181`     | Abstract base for streaming response parsing           |
| `ResponseParserManager`  | `lmdeploy/serve/parsers/response_parser.py:24`           | Registry for response parsers                          |
| `ToolParser`             | `lmdeploy/serve/parsers/tool_parser/tool_parser.py:72-167`| Base tool call parsing logic                           |
| `ToolParserManager`      | `lmdeploy/serve/parsers/tool_parser/tool_parser.py:19`   | Registry for tool parsers                              |
| `Glm47ToolParser`        | `lmdeploy/serve/parsers/tool_parser/glm47_tool_parser.py:10-75` | Parser for GLM 4.7 style XML tool calls               |
| `GptOssResponseParser`   | `lmdeploy/serve/parsers/_openai_harmony.py:40-158`       | Harmony-based streaming parser for GPT-OSS            |
| `GuidedDecodingManager`  | `lmdeploy/pytorch/engine/guided_process.py:14-102`       | Manages compiled grammar processors and token constraints |
| `GuidedDecoding` (TM)    | `src/turbomind/generation/guided_decoding.cc:10-143`     | TurboMind C++ guided decoding enforcing token masks   |

---

## 10. Parser Operation State Machine (Simplified)

```mermaid
stateDiagram-v2
  [*] --> Idle : Start streaming
  Idle --> ToolBlockOpen : Detect tool call open tag
  ToolBlockOpen --> ParsingToolCall : Collect call name and args
  ParsingToolCall --> ParsingToolArgs : Parse argument key/values incrementally
  ParsingToolArgs --> ToolBlockClosed : Detect tool call close tag/end
  ToolBlockClosed --> Idle : Emit completed tool call delta
```

---

## 11. Summary

- The **Tool Calling and Reasoning Parsers** framework in LMDeploy is extensible, supporting multiple model-specific formats.
- It provides streaming token-level parsing, producing structured outputs including **tool calls** with parsed arguments.
- Special parsers like GPT-OSS Harmony provide advanced parsing using external grammar parsers.
- Integration with guided decoding enables strong typed constraints during generation for `tool_choice="required"` and structured outputs.
- The framework is realized via registries (`ResponseParserManager`, `ToolParserManager`, `ReasoningParserManager`) for dynamic selection per model.
- This subsystem underpins LMDeploy's OpenAI-compatible API server's ability to interact with models that perform tool calling, reasoning, and structured output generation.

---

## Sources

- `lmdeploy/serve/parsers/response_parser.py:1-181`  
- `lmdeploy/serve/parsers/tool_parser/tool_parser.py:1-167`  
- `lmdeploy/serve/parsers/tool_parser/glm47_tool_parser.py:1-75`  
- `lmdeploy/serve/parsers/_openai_harmony.py:1-158`  
- `lmdeploy/pytorch/engine/guided_process.py:1-102`  
- `src/turbomind/generation/guided_decoding.cc:1-143`  
- `tests/test_lmdeploy/serve/parsers/test_gpt_oss_parser.py:1-194`  
- `docs/en/llm/api_server_tools.md:1-172`

---

