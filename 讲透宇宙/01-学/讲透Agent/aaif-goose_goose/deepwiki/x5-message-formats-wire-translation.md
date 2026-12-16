<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · extra page Message Formats & Wire Translation · fetched 2026-11-13 -->

# Message Formats & Wire Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose-provider-types/src/formats/anthropic.rs](crates/goose-provider-types/src/formats/anthropic.rs)
- [crates/goose-provider-types/src/formats/databricks.rs](crates/goose-provider-types/src/formats/databricks.rs)
- [crates/goose-provider-types/src/formats/google.rs](crates/goose-provider-types/src/formats/google.rs)
- [crates/goose-provider-types/src/formats/openai.rs](crates/goose-provider-types/src/formats/openai.rs)
- [crates/goose-provider-types/src/formats/openai_responses.rs](crates/goose-provider-types/src/formats/openai_responses.rs)
- [crates/goose-provider-types/src/mcp_utils.rs](crates/goose-provider-types/src/mcp_utils.rs)
- [crates/goose-provider-types/src/model.rs](crates/goose-provider-types/src/model.rs)
- [crates/goose-provider-types/tests/openai_responses_cache_usage.rs](crates/goose-provider-types/tests/openai_responses_cache_usage.rs)
- [crates/goose-providers/src/databricks_v2.rs](crates/goose-providers/src/databricks_v2.rs)
- [crates/goose-providers/src/google.rs](crates/goose-providers/src/google.rs)
- [crates/goose-sdk/src/bindings.rs](crates/goose-sdk/src/bindings.rs)
- [crates/goose/src/providers/bedrock.rs](crates/goose/src/providers/bedrock.rs)
- [crates/goose/src/providers/formats/bedrock.rs](crates/goose/src/providers/formats/bedrock.rs)
- [crates/goose/src/providers/sagemaker_tgi.rs](crates/goose/src/providers/sagemaker_tgi.rs)
- [crates/goose/src/providers/toolshim.rs](crates/goose/src/providers/toolshim.rs)

</details>



This page documents how Goose translates its internal canonical message representation (`Message` and `MessageContentBlock`) into target provider wire formats (OpenAI, OpenAI Responses, Anthropic, Google, Databricks, AWS Bedrock, SageMaker TGI, and Snowflake). It covers serialization routines, streaming chunk parsing, multi-modal payload conversion, thinking block lifecycle management, and the `ToolShim` fallback mechanism for models lacking native tool calling.

---

## 1. Internal Message Architecture & Sanitization

Goose defines its core conversation structure using `Message` and `MessageContentBlock` within `crates/goose-provider-types/src/conversation/message.rs` [crates/goose-provider-types/src/conversation/message.rs:1-170](). 

When messages are deserialized from storage or received from client boundaries, content is automatically normalized, migrating legacy structures (such as old `reasoning` blocks into modern `thinking` blocks) and stripping invisible Unicode tags via `sanitize_unicode_tags` [crates/goose-provider-types/src/conversation/message.rs:21-79](). Provider metadata (such as tool call titles, external dispatch markers, and provider indices) is stored in `ProviderMetadata` maps associated with requests [crates/goose-provider-types/src/conversation/message.rs:81-168]().

**Conversation Translation Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_User["UserPromptAndToolOutput"] -->|Input| Core_Msg["MessageStruct"]
        LLM_Gen["LLMOutputTokenStream"] -->|StreamChunk| Core_Stream["MessageStream"]
    end

    subgraph "CodeEntitySpace"
        Core_Msg --> format_messages["format_messages()"]
        format_messages --> openai_fmt["crates/goose-provider-types/src/formats/openai.rs"]
        format_messages --> anthropic_fmt["crates/goose-provider-types/src/formats/anthropic.rs"]
        format_messages --> google_fmt["crates/goose-provider-types/src/formats/google.rs"]
        format_messages --> databricks_fmt["crates/goose-provider-types/src/formats/databricks.rs"]
        format_messages --> bedrock_fmt["crates/goose/src/providers/formats/bedrock.rs"]
    end

    subgraph "WireSpace"
        openai_fmt --> OpenAI_API["ChatCompletionsOrResponsesAPI"]
        anthropic_fmt --> Anthropic_API["AnthropicMessagesAPI"]
        google_fmt --> Google_API["GeminiGenerateContentAPI"]
        databricks_fmt --> Databricks_API["DatabricksServingEndpoints"]
        bedrock_fmt --> Bedrock_API["BedrockConverseAPI"]
    end
```
Sources: `[crates/goose-provider-types/src/conversation/message.rs:21-79]`, `[crates/goose-provider-types/src/formats/openai.rs:197-212]`, `[crates/goose-provider-types/src/formats/anthropic.rs:177-187]`, `[crates/goose-provider-types/src/formats/google.rs:76-110]`, `[crates/goose-provider-types/src/formats/databricks.rs:122-140]`, `[crates/goose/src/providers/formats/bedrock.rs:34-38]()`

---

## 2. Provider Wire Formats & Translation Modules

Each provider integration relies on a dedicated format module inside `crates/goose-provider-types/src/formats/` or provider crates to handle JSON schema construction and type mapping.

### OpenAI & OpenAI-Compatible
The OpenAI format (`crates/goose-provider-types/src/formats/openai.rs`) provides payload structuring for OpenAI and compatible backends (Ollama, vLLM, OpenRouter). 
- **Tool Calls:** Serialized into the `tool_calls` array [crates/goose-provider-types/src/formats/openai.rs:205-217](). Truncation checks inspect argument completeness and emit `output_token_limit_tool_error` if output limits truncate JSON arguments [crates/goose-provider-types/src/formats/openai.rs:57-65]().
- **Reasoning Deltas:** Decoded via the `Delta` struct, prioritizing `reasoning_content` (DeepSeek/OpenRouter) over `reasoning` (vLLM) [crates/goose-provider-types/src/formats/openai.rs:134-148]().
- **OpenAI Responses API:** Implemented in `crates/goose-provider-types/src/formats/openai_responses.rs`, translating `ResponsesApiResponse` and `ResponseOutputItem` variants into canonical message formats [crates/goose-provider-types/src/formats/openai_responses.rs:25-91]().

### Anthropic (Claude)
The Anthropic format (`crates/goose-provider-types/src/formats/anthropic.rs`) targets the Anthropic Messages API.
- **Thinking Blocks:** Governed by `ThinkingType` (Adaptive, Enabled, Disabled) and configuration flags in `AnthropicFormatOptions` [crates/goose-provider-types/src/formats/anthropic.rs:52-71]().
- **Prompt Caching:** Ephemeral prompt caching is injected via the `cache_control` helper emitting `{"type": "ephemeral"}` blocks [crates/goose-provider-types/src/formats/anthropic.rs:129-136]().
- **Stale Thinking Detection:** `thinking_block_is_stale` prevents context corruption when a user switches models mid-session by validating requested versus resolved model metadata [crates/goose-provider-types/src/formats/anthropic.rs:146-159]().

### AWS Bedrock & SageMaker TGI
- **Bedrock:** Implemented across `crates/goose/src/providers/bedrock.rs` and `crates/goose/src/providers/formats/bedrock.rs`, translating messages for AWS Bedrock's `Converse` and `ConverseStream` APIs. It normalizes model IDs (stripping `-v1:0` version suffixes) [crates/goose/src/providers/formats/bedrock.rs:111-115](), builds `InferenceConfiguration` for tokens and temperature [crates/goose/src/providers/formats/bedrock.rs:135-149](), and handles Anthropic thinking blocks via `bedrock_anthropic_thinking_fields` [crates/goose/src/providers/formats/bedrock.rs:33-96]().
- **SageMaker TGI:** Implemented in `crates/goose/src/providers/sagemaker_tgi.rs`, formatting requests into text prompt strings and executing inference requests against SageMaker endpoints with specialized token and retry configurations [crates/goose/src/providers/sagemaker_tgi.rs:96-168]().

### Google Gemini
The Google format (`crates/goose-provider-types/src/formats/google.rs`) maps conversations to the `contents` and `parts` structure.
- **Thought Signatures:** Loop continuity across turns is maintained by injecting `thoughtSignature` metadata (`metadata_with_signature`) into model response parts [crates/goose-provider-types/src/formats/google.rs:23-38]().
- **Safety & Visibility Filtering:** Automatically strips internal control blocks such as `ToolConfirmationRequest` and `ActionRequired` before transmitting payloads to Gemini [crates/goose-provider-types/src/formats/google.rs:83-92]().

### Databricks & Snowflake
Databricks and Snowflake integrations adapt Anthropic and OpenAI wire shapes for managed endpoints. Databricks V2 (`crates/goose-providers/src/databricks_v2.rs`) and Databricks format (`crates/goose-provider-types/src/formats/databricks.rs`) format reasoning blocks with a structured `summary` array and enforce consecutive `tool`-role ordering for hosted Claude endpoints [crates/goose-provider-types/src/formats/databricks.rs:65-124](), [crates/goose-providers/src/databricks_v2.rs:185-188]().

Sources: `[crates/goose-provider-types/src/formats/openai.rs:57-148]`, `[crates/goose-provider-types/src/formats/openai_responses.rs:25-91]`, `[crates/goose-provider-types/src/formats/anthropic.rs:52-159]`, `[crates/goose-provider-types/src/formats/google.rs:23-92]`, `[crates/goose-provider-types/src/formats/databricks.rs:65-124]`, `[crates/goose/src/providers/formats/bedrock.rs:33-149]`, `[crates/goose/src/providers/sagemaker_tgi.rs:96-168]`, `[crates/goose-providers/src/databricks_v2.rs:185-188]()`

---

## 3. Streaming and Thinking Block Propagation

Goose parses incoming server-sent event (SSE) streams into a uniform `MessageStream`. 

**Streaming Data Translation Sequence**
```mermaid
sequenceDiagram
    participant Provider as "OpenAiProvider<br/>(crates/goose-providers/src/openai.rs)"
    participant StreamParser as "StreamingChunk<br/>(openai.rs)"
    participant Formatter as "format_messages_with_options<br/>(crates/goose-provider-types)"
    participant AgentLoop as "AgentLoop<br/>(crates/goose/src/agents/)"

    Provider->>StreamParser: "NextSSEChunk"
    StreamParser-->>Provider: "DeltaTextOrReasoningOrToolCall"
    Provider->>Formatter: "MapDeltaToContentBlock"
    alt ReasoningDelta
        Formatter->>AgentLoop: "MessageContentBlock::Thinking"
    else TextDelta
        Formatter->>AgentLoop: "MessageContentBlock::Text"
    else ToolCallDelta
        Formatter->>AgentLoop: "MessageContentBlock::ToolRequest"
    end
```
Sources: `[crates/goose-provider-types/src/formats/openai.rs:128-174]`, `[crates/goose-provider-types/src/formats/openai_responses.rs:177-213]()`

Thinking and reasoning blocks are treated as first-class citizens across providers, normalized into `MessageContentBlock::Thinking` regardless of whether the wire format uses `reasoning_content` (OpenAI), `thinking` blocks (Anthropic), or `thoughtSignature` (Google) [crates/goose-provider-types/src/formats/openai.rs:141-148](), [crates/goose-provider-types/src/formats/anthropic.rs:52-71](), [crates/goose-provider-types/src/formats/google.rs:23-38]().

Sources: `[crates/goose-provider-types/src/formats/openai.rs:128-174]`, `[crates/goose-provider-types/src/formats/openai_responses.rs:177-213]`, `[crates/goose-provider-types/src/formats/google.rs:23-38]()`

---

## 4. Tool Schemas and ToolShim

Goose extensions expose tools via the Model Context Protocol (MCP). These tool schemas are translated into provider-specific function definitions during request building.

For models lacking native tool-calling support, the `ToolShim` module (`crates/goose/src/providers/toolshim.rs`) intercepts text outputs, submits them to an interpreter backend (`OllamaInterpreter` or local llama.cpp), and parses structured tool intentions back into canonical `ToolRequest` structures [crates/goose/src/providers/toolshim.rs:1-90]().

- **Tool Name Resolution:** `resolve_tool_name` handles fuzzy matching, stripping prefixes like `functions.` and converting dot notation into double-underscore conventions (`__`) to match registered tools [crates/goose/src/providers/toolshim.rs:118-164]().
- **Sanitization:** `sanitize_function_name` guarantees compliance with strict upstream regex constraints required by OpenAI and Google API endpoints [crates/goose-provider-types/src/formats/openai.rs:1-50]().

Sources: `[crates/goose/src/providers/toolshim.rs:1-164]`, `[crates/goose-provider-types/src/formats/openai.rs:1-50]()`

---

## 5. Multi-Modal and Binary Data Normalization

Multi-modal inputs (images and documents) are handled uniformly across different provider formats:
- **OpenAI/Compatible:** Images are encoded as base64 data URLs via `convert_image` and `detect_image_path` [crates/goose-provider-types/src/formats/openai.rs:5-10]().
- **Databricks:** Inline images within tool results are extracted into separate `user`-role messages to comply with upstream parser expectations [crates/goose-provider-types/src/formats/databricks.rs:65-90]().
- **Google Gemini:** Binaries are placed directly into `inlineData` request parts [crates/goose-provider-types/src/formats/google.rs:163-170]().

Sources: `[crates/goose-provider-types/src/formats/openai.rs:5-10]`, `[crates/goose-provider-types/src/formats/databricks.rs:65-90]`, `[crates/goose-provider-types/src/formats/google.rs:163-170]()`

---

