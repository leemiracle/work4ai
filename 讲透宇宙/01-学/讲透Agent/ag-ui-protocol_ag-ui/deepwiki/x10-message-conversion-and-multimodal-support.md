<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Message Conversion and Multimodal Support · fetched 2026-11-13 -->

# Message Conversion and Multimodal Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/langgraph/cross-runtime-parity-cases.json](integrations/langgraph/cross-runtime-parity-cases.json)
- [integrations/langgraph/python/ag_ui_langgraph/utils.py](integrations/langgraph/python/ag_ui_langgraph/utils.py)
- [integrations/langgraph/python/tests/test_emit_events.py](integrations/langgraph/python/tests/test_emit_events.py)
- [integrations/langgraph/python/tests/test_media_preservation.py](integrations/langgraph/python/tests/test_media_preservation.py)
- [integrations/langgraph/python/tests/test_message_conversion.py](integrations/langgraph/python/tests/test_message_conversion.py)
- [integrations/langgraph/python/tests/test_multimodal.py](integrations/langgraph/python/tests/test_multimodal.py)
- [integrations/langgraph/python/tests/test_reasoning_content.py](integrations/langgraph/python/tests/test_reasoning_content.py)
- [integrations/langgraph/python/tests/test_state_merging.py](integrations/langgraph/python/tests/test_state_merging.py)
- [integrations/langgraph/typescript/src/__tests__/public-run-errors.test.ts](integrations/langgraph/typescript/src/__tests__/public-run-errors.test.ts)
- [integrations/langgraph/typescript/src/gemini-video.test.ts](integrations/langgraph/typescript/src/gemini-video.test.ts)
- [integrations/langgraph/typescript/src/media-preservation.test.ts](integrations/langgraph/typescript/src/media-preservation.test.ts)
- [integrations/langgraph/typescript/src/message-conversion.test.ts](integrations/langgraph/typescript/src/message-conversion.test.ts)
- [integrations/langgraph/typescript/src/utils.test.ts](integrations/langgraph/typescript/src/utils.test.ts)
- [integrations/langgraph/typescript/src/utils.ts](integrations/langgraph/typescript/src/utils.ts)

</details>



This section details the bidirectional message conversion process between the AG-UI protocol's native message format and LangChain's message format, in the context of the LangGraph integration. It thoroughly documents the handling of multimodal content such as images, audio, video, and documents, the contract for malformed input processing, and how parity is maintained between the Python and TypeScript runtimes of the adapter to ensure consistent behavior across environments.

---

## Purpose and Scope

The LangGraph integration bridges AG-UI messages with LangChain's message formats for agent conversations. This conversion layer:

- Converts AG-UI messages to LangChain format (`agui_messages_to_langchain`)
- Converts LangChain messages to AG-UI format (`langchain_messages_to_agui`)
- Handles multimodal content types following the AG-UI and LangChain content part contracts
- Implements a malformed-input contract that guarantees stability and graceful degradation on invalid inputs without throwing exceptions
- Maintains cross-runtime parity, ensuring that the Python and TypeScript adapters produce consistent outputs for the same inputs

This document focuses on the internals and data flows of these conversions, including how to handle complex multimodal inputs and the interface contract for tool calls and reasoning messages.

---

## 1. Bidirectional Message Conversion Functions

### 1.1 `agui_messages_to_langchain`

- **Role:** Converts a list of AG-UI protocol `Message` objects into LangChain SDK-compatible message objects.
- **Key Behavior:**
  - Supports all AG-UI roles: `user` → `HumanMessage`, `assistant` → `AIMessage`, `system` → `SystemMessage`, `tool` → `ToolMessage`.
  - Assistant messages with reasoning blocks (`ReasoningMessage`) are folded onto adjacent assistant messages as reasoning content blocks.
  - Tool calls and tool results are converted with proper parsing of JSON arguments, supporting corrupted JSON by substituting empty objects to avoid exceptions (malformed-input contract).
  - Includes detailed conversion of multimodal content parts within message content arrays (see Section 2).
- **Implementation:** Defined in [`integrations/langgraph/python/ag_ui_langgraph/utils.py:23-175`](), [`integrations/langgraph/typescript/src/utils.ts:18-183`]().
- **Errors:** Unsupported message roles throw explicit errors.

### 1.2 `langchain_messages_to_agui`

- **Role:** Converts LangChain-compatible messages back into AG-UI protocol messages.
- **Key Behavior:**
  - Converts LangChain message types (`human`, `ai`, `system`, `tool`) back to their AG-UI counterparts (`user`, `assistant`, `system`, `tool`).
  - Flattens LangChain content blocks into AG-UI content parts using a precise mapping of multimodal blocks (see Section 2).
  - Tool results convert their content accordingly, including support for string or block arrays.
- **Implementation:** Defined in [`integrations/langgraph/python/ag_ui_langgraph/utils.py:1030-1119`](), [`integrations/langgraph/typescript/src/utils.ts:700-780`]().
- **Robustness:** Safely handles missing or malformed content without crashing.

Sources:
- [`integrations/langgraph/python/ag_ui_langgraph/utils.py:23-175`]()
- [`integrations/langgraph/typescript/src/utils.ts:18-183`]()

---

## 2. Multimodal Content Handling

AG-UI's flexible content model supports rich multimodal message parts, which must be carefully translated to/from LangChain blocks that use distinct content conventions.

### 2.1 Supported Multimodal Content Types

| AG-UI Content Type       | LangChain Content Block Type  | Description                                           |
|-------------------------|-------------------------------|-------------------------------------------------------|
| `TextInputContent`       | `text`                        | Plain text part                                       |
| `ImageInputContent`      | `image_url`                   | Images with remote URLs or base64 data URLs          |
| `AudioInputContent`      | `audio`                       | Audio attachments with preserved MIME and filename  |
| `VideoInputContent`      | `image_url` (note exception)  | Video retains `image_url` block for Gemini compatibility |
| `DocumentInputContent`   | `file`                        | Document attachments preserving MIME and filename   |
| `BinaryInputContent`     | Legacy support routed as above| Legacy binary content mapped to multimodal blocks     |

- Video handling remains aligned with TypeScript historic `image_url` shape for compatibility with Gemini models. Filename and MIME info are maintained on the message attachments but cannot be embedded inside the `image_url` block itself.

### 2.2 Conversion Details

#### AG-UI → LangChain

- Content is converted such that:
  - Text parts become `{ type: "text", text: ... }`
  - Image parts with URL or base64 data become `{ type: "image_url", image_url: { url: ... } }`, with filenames recorded separately on the message.
  - Audio and document content are converted to `{ type: "audio" | "file", source_type: "url" | "base64", url?: string, data?: string, mime_type?: string, filename?: string }`.
- Inline media data uses base64 data URLs with MIME normalized where applicable (e.g., WAV and MP3 aliases are standardized).
- Remote URLs are preserved without fetching or dereferencing.
- The adapter warns and drops unsupported or unrecognized input parts gracefully.

#### LangChain → AG-UI

- LangChain blocks are mapped back into the precise AG-UI ContentPart instances.
- Metadata like filenames is restored from attachments associated with the message, avoiding pollution of individual blocks with unaccepted fields.
- Ensures no metadata leaks into LangChain blocks that would cause provider errors.
  
### 2.3 Inline Data URL Handling

- Base64-encoded data URLs are parsed into separate MIME, data payload parts.
- Parsing preserves the entire payload without truncation or decoding.
- Proper detection of `;base64` parameter is done robustly to handle all valid data URLs.

### 2.4 Media Source Types

| Source Type | Notes                                           |
|-------------|------------------------------------------------|
| `data`      | Base64 inline data                             |
| `url`       | Remote URL, may be HTTP/S or data URL         |
| `file`      | Legacy provider handle, unsupported in converter (dropped with warning) |

### 2.5 Multimodal Conversion Flow Diagram

```mermaid
flowchart TD
    AGUI["UserMessage / AssistantMessage (ag_ui.core)"]
    AGUI_Content["ContentItem Union (ag_ui_langgraph/utils.py)"]
    ConverterTS["aguiMessagesToLangChain (integrations/langgraph/typescript/src/utils.ts)"]
    ConverterPY["agui_messages_to_langchain (integrations/langgraph/python/ag_ui_langgraph/utils.py)"]
    LangChainMsg["HumanMessage / AIMessage (langchain_core.messages)"]
    LangChain_Content["LangChain Content Blocks (text, image_url, audio, file)"]
    
    AGUI --> AGUI_Content
    AGUI_Content -->|Conversion| ConverterTS
    AGUI_Content -->|Conversion| ConverterPY
    ConverterTS -->|Output| LangChain_Content
    ConverterPY -->|Output| LangChain_Content
    LangChain_Content -->|Reverse Conversion| ConverterTS
    LangChain_Content -->|Reverse Conversion| ConverterPY
    ConverterTS -->|Output| AGUI
    ConverterPY -->|Output| AGUI
    
    style ConverterTS stroke-dasharray: 5 5
    style ConverterPY stroke-dasharray: 5 5
```

**Description:** Both the TypeScript and Python adapters implement the `agui_messages_to_langchain` and `langchain_messages_to_agui` conversion interfaces, working on AG-UI content parts and LangChain content blocks respectively, preserving content fidelity across text and multimodal data.

Sources:
- [`integrations/langgraph/python/ag_ui_langgraph/utils.py:1-168`]()
- [`integrations/langgraph/typescript/src/utils.ts:1-1844`]()
- [`integrations/langgraph/python/tests/test_multimodal.py:1-190`]()
- [`integrations/langgraph/typescript/src/utils.test.ts:1-201`]()

---

## 3. Malformed-Input Contract

Message converters operate under a well-defined malformed-input contract to enhance robustness and operational safety:

- **No Exceptions on Malformed Input:** Conversion functions never raise exceptions due to malformed or partially corrupted input (e.g., invalid JSON in tool call arguments). They sanitize data and provide sensible fallbacks (e.g., empty args object).
- **Logging Drops:** When content parts are dropped due to incompatibility or unrecognized types, a warning prefixed with `"Dropping "` is logged exactly once per dropped item.
- **Graceful Fallbacks:** Unknown roles or unsupported content parts cause explicit errors at the message level only, ensuring that the overall conversation flow remains uninterrupted.
- **API Contract:** The adapter converts entire message lists atomically, enabling stable and repeatable agent state playback.

This contract guarantees that partial message corruption or unmodeled extensions do not cause cascading failures or agent hangs.

Sources:
- [`integrations/langgraph/python/tests/test_message_conversion.py:73-106`]()
- [`integrations/langgraph/cross-runtime-parity-cases.json:1-101`]()

---

## 4. Parity and Cross-Runtime Consistency

Maintaining exact parity between the Python and TypeScript LangGraph adapters is critical for consistent user experience and developer debugging.

### 4.1 Parity Test Data

- A comprehensive set of cross-runtime parity test cases exists in `integrations/langgraph/cross-runtime-parity-cases.json`.
- Each case details the normalized canonical output expected from both adapters.
- The file serves as the single source of truth for expected conversion results.

### 4.2 Parity Policies

- Both runtimes accept identical input cases and must produce outputs that match the canonical "kept" output exactly.
- The number of dropped content parts and the count of logged warnings is also verified per run.
- Parity testing detects divergences caused by independent codebase drift and enforces synchronized fixes.
- The adapters tolerate minor vocabulary differences by projecting outputs into the canonical test form but do not hide conversions or lost metadata.

### 4.3 Special Case: Video Handling

- Video parts are mapped to LangChain's `image_url` blocks outbound (AG-UI → LangChain) to preserve compatibility with Gemini provider expectations.
- This behavior is documented as an exception in the parity contract and supported by tests.

Sources:
- [`integrations/langgraph/cross-runtime-parity-cases.json:1-101`]()
- [`integrations/langgraph/typescript/src/media-preservation.test.ts:72-154`]()

---

## 5. Tool Calls and Reasoning Messages

### 5.1 Tool Calls

- AG-UI `ToolCall` and `FunctionCall` messages with JSON string arguments are deserialized to LangChain tool call structures with safely parsed arguments.
- Incomplete or corrupted JSON arguments default to empty argument dictionaries without throwing.
- Tool results convert their content either as strings or multimodal part arrays faithfully.

### 5.2 Reasoning Messages

- `ReasoningMessage` objects adjacent to assistant messages perform inline chain-of-thought reflection.
- These are folded into the assistant `AIMessage` content array as special reasoning blocks.
- Reasoning blocks are not standalone messages at the LangChain level to avoid duplication but are preserved fully internally.

Sources:
- [`integrations/langgraph/python/tests/test_message_conversion.py:48-106`]()
- [`integrations/langgraph/typescript/src/message-conversion.test.ts:118-135`]()

---

## 6. Data Flow Summary

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant AGUI as "AGUIMessage (ag_ui.core)"
    participant LangGraph as "LangGraphAgent (ag_ui_langgraph)"
    participant LangChain as "LangChainMessage (langchain_core.messages)"
    participant Provider as "ChatModel"

    Client->>AGUI: "Compose User and Assistant Messages with multimodal content"
    AGUI->>LangGraph: "agui_messages_to_langchain(messages)"
    LangGraph->>LangChain: "Emit LangChain message array with content blocks"
    LangChain->>Provider: "Send messages for inference or processing"
    Provider-->>LangChain: "Return completion events"
    LangChain->>LangGraph: "Receive messages from provider"
    LangGraph->>AGUI: "langchain_messages_to_agui(messages)"
    AGUI->>Client: "Stream converted AG-UI messages with tool calls, multimodal parts"
```

- The client communicates using AG-UI messages.
- LangGraph adapter converts these into LangChain messages with structured content blocks for the AI model.
- Responses from models follow the inverse conversion path.
- Multimodal content and tool calls are seamlessly serialized/deserialized in this pipeline.

Sources:
- [`integrations/langgraph/python/ag_ui_langgraph/utils.py:23-1119`]()
- [`integrations/langgraph/typescript/src/utils.ts:18-780`]()

---

## 7. Notable Implementation Details and Files

| Component                       | File Path / Lines                        | Description                                            |
|--------------------------------|----------------------------------------|--------------------------------------------------------|
| Core Python utility and types   | `integrations/langgraph/python/ag_ui_langgraph/utils.py:1-2000` | Contains `agui_messages_to_langchain` and helper functions for content part conversions. Manages binary inputs, media source normalization, and error resilience. |
| Core TypeScript utility         | `integrations/langgraph/typescript/src/utils.ts:1-1835` | Corresponding TypeScript implementations of message converters, media normalization, and filename management, including MIME alias normalization. |
| Python Multimodal Unit Tests    | `integrations/langgraph/python/tests/test_multimodal.py:1-4379` | Validates multimodal conversion correctness, ensuring filename and MIME preservation and robust fallback on legacy binary content. |
| TypeScript Multimodal Tests     | `integrations/langgraph/typescript/src/utils.test.ts:1-3786` | Parallel test suite for multimodal message conversion and block preservation adherence. |
| Python Message Conversion Tests | `integrations/langgraph/python/tests/test_message_conversion.py:1-663` | Covers conversion of all message roles, tool call arguments resilience, and reasoning folding. |
| Cross-Runtime Parity Cases File | `integrations/langgraph/cross-runtime-parity-cases.json`          | Authoritative test cases ensuring output consistency between Python and TypeScript adapters. |
| TypeScript Media Preservation Tests | `integrations/langgraph/typescript/src/media-preservation.test.ts:1-526` | Tests filename and media content preservation for inline and remote sources, including video compatibility edge cases. |
| Python Media Preservation Tests | `integrations/langgraph/python/tests/test_media_preservation.py:1-315` | Verifies provider-neutral attachment conversion without API requests or data loss. |

Sources:
- [`integrations/langgraph/python/ag_ui_langgraph/utils.py:1-1980`]()
- [`integrations/langgraph/typescript/src/utils.ts:1-183`]()

---

## 8. Summary

The message conversion and multimodal support layer in the LangGraph integration constitutes a vital middleware ensuring smooth interoperability between AG-UI protocol clients and LangChain-based language models. With robust malformed input handling, meticulous media content preservation, and rigorous cross-runtime parity enforcement, this component guarantees a consistent, extensible, and reliable conversational AI experience.

---

# References

- [`integrations/langgraph/python/ag_ui_langgraph/utils.py:1-1980`]()
- [`integrations/langgraph/typescript/src/utils.ts:1-183`]()
- [`integrations/langgraph/python/tests/test_multimodal.py:1-190`]()
- [`integrations/langgraph/typescript/src/utils.test.ts:1-201`]()
- [`integrations/langgraph/python/tests/test_message_conversion.py:1-173`]()
- [`integrations/langgraph/cross-runtime-parity-cases.json:1-101`]()
- [`integrations/langgraph/typescript/src/media-preservation.test.ts:1-223`]()
- [`integrations/langgraph/python/tests/test_media_preservation.py:1-162`]()
- [`integrations/langgraph/typescript/src/message-conversion.test.ts:1-165`]()

---

