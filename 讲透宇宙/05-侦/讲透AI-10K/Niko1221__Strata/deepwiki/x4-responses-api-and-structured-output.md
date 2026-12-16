<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · extra page Responses API and Structured Output · fetched 2026-11-19 -->

# Responses API and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [serve/frontend.py](serve/frontend.py)
- [serve/server.py](serve/server.py)
- [serve/test_dsv41.py](serve/test_dsv41.py)
- [serve/test_history_tools.py](serve/test_history_tools.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_param_end_options.py](serve/test_param_end_options.py)
- [serve/test_parser_call_scan.py](serve/test_parser_call_scan.py)
- [serve/test_parser_markdown_code.py](serve/test_parser_markdown_code.py)
- [serve/test_parser_track.py](serve/test_parser_track.py)
- [serve/test_quoted_call_values.py](serve/test_quoted_call_values.py)
- [serve/test_stop_holdback.py](serve/test_stop_holdback.py)
- [serve/test_tool_search.py](serve/test_tool_search.py)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



### Purpose and Scope

This page details the implementation and data flow of the OpenAI-compatible Responses API (`POST /v1/responses`) and structured output handling in Strata. It specifically covers the transformation and validation of response data, grammar-constrained decoding hints, tokenizer-level detokenization, and handling of plain (protected) spans within input text. The key modules are `serve/responses.py` [serve/server.py:88-88]() and `serve/structured.py` [serve/server.py:86-86](), complemented by tokenizer utilities in `tools/strata_tokenizer.py`. This page explains how requests are parsed and normalized, how response structure and JSON schema validation are enforced, and how tokenization manages special literals and detokenization for client streaming.

Sources: [serve/server.py:86-88](), [serve/responses.py:1-21](), [serve/structured.py:1-9]()

---

### 1. Responses API Endpoint Shape and Parsing

The `/v1/responses` endpoint provides a stateless interface for chat-style completions where the client sends the entire conversation with each request, including intermediate reasoning or tool call items. This design follows Codex CLI's `store:false` approach, obviating server-side conversation state storage [serve/responses.py:1-21]().

#### Key Components

- **`input_messages(req: dict) -> list[dict]`**  
  Converts a Requests API format (with `instructions`, `input`, reasoning, tools, etc.) into a canonical list of chat messages suitable for the chat completion template [serve/responses.py:128-135]().

- **Content Normalization (`_content(content, param)`)**  
  Validates message or tool output content, permitting strings or arrays of parts. Supported parts include various text types and only images passed as `image_url` references [serve/responses.py:57-86]().

- **Reasoning Text Extraction (`_reasoning_text(item, param)`)**  
  Extracts the model’s thought process embedded as `reasoning_text` parts or via an internally encoded `"encrypted_content"` string prefixed with `strata.r1:` and base64-encoded JSON [serve/responses.py:88-102]().

- **Function Call Arguments Parsing (`_arguments(raw, param)`)**  
  Converts a call's raw arguments JSON string to a dictionary for template rendering [serve/responses.py:105-119]().

#### Data Flow Diagram: Request Parsing to Engine Invocation

```mermaid
graph TD
    Client["ClientHttpPostV1Responses"] --> Parse["serve_responses_py:input_messages"]
    Parse --> Content["serve_responses_py:_content"]
    Parse --> Reasoning["serve_responses_py:_reasoning_text"]
    Parse --> Arguments["serve_responses_py:_arguments"]
    Content --> ChatTpl["serve_frontend_py:ChatTemplate"]
    Reasoning --> ChatTpl
    Arguments --> ChatTpl
    ChatTpl --> Engine["serve_server_py:Service.run"]
```
Sources: [serve/responses.py:1-135](), [serve/server.py:23-26]()

---

### 2. Structured Output and Schema Validation

Strata supports enforcing structured output via JSON Schema. The underlying engine does not have a grammar decoder; thus, any generation failing to produce valid JSON objects is rejected as an error at the response layer [serve/structured.py:1-9]().

#### Core Functionality

- **`prepare_format(response_format, messages, with_tools=False)`**  
  Analyses the desired output format declared by the client, supporting `"text"`, `"json_object"`, and `"json_schema"`. It inspects the schema to verify it accepts only JSON objects at the root and recursively prohibits remote `$ref` references [serve/structured.py:83-148]().

- **`_only_objects(node, root, refs=())`**  
  A helper that recursively validates that all branches of a schema accept strictly JSON objects [serve/structured.py:54-81]().

- **Optional `jsonschema` integration**  
  Strata dynamically imports `jsonschema` and `referencing` package modules on first use via `jsonschema_modules()` [serve/structured.py:75-92]().

#### Data Flow Diagram: Structured Output Preparation and Validation

```mermaid
graph TD
    Req["IncomingHttpRequestResponseFormat"] --> Prepare["serve_structured_py:prepare_format"]
    Prepare --> CheckObjects["serve_structured_py:_only_objects"]
    CheckObjects --> JsonSchemaInstalled{"jsonschemaInstalled"}
    JsonSchemaInstalled -- Yes --> UseJsonSchema["jsonschema_validators_validator_for"]
    JsonSchemaInstalled -- No --> UseBasicValidator["serve_structured_py:_ObjectOnly"]
    UseJsonSchema --> InjectDirective["InjectSystemMessageDirective"]
    UseBasicValidator --> InjectDirective
    InjectDirective --> RunEngine["serve_server_py:Service.run"]
```
Sources: [serve/structured.py:1-148](), [serve/server.py:23-26]()

---

### 3. Tokenizer-Side Detokenization and Plain-Span Handling

Strata’s tokenizer system, implemented in `tools/strata_tokenizer.py`, ensures lossless roundtrip between UTF-8 text and token IDs using a byte-level BPE with special token handling [tools/strata_tokenizer.py:1-128]().

#### Highlights

- **Byte-to-Unicode Mapping (`bytes_to_unicode()`)**  
  Maps raw bytes (0-255) to 256 printable Unicode codepoints reversibly [tools/strata_tokenizer.py:25-46]().

- **`Tokenizer` Class**  
  Manages vocabulary tokens, token type metadata (control tokens vs user-defined special tokens), and BPE merge ranks [tools/strata_tokenizer.py:67-118]().

- **Plain Span Handling**  
  The tokenizer accepts a `plain` parameter to skip BPE and special token parsing for specified character spans [tools/strata_tokenizer.py:67-118]().

- **Incremental Detokenization**  
  The streaming detokenizer (`Detokenizer` in `serve/server.py`) incrementally converts token IDs back into text, holding incomplete UTF-8 byte sequences in a buffer [serve/server.py:1-26]().

Sources: [tools/strata_tokenizer.py:1-128](), [serve/server.py:1-26]()

---

### 4. Integration: Bridging Natural Language Space to Code Entity Space

To connect abstract client request concepts to the underlying execution entities, the following architecture mappings tie natural language inputs and output formats directly to their processing functions within `serve/` and `tools/`.

#### System-to-Code Mapping Diagram

```mermaid
graph TD
    NLInput["NaturalLanguagePromptOrResponsesInput"] --> ParseRoute["serve_responses_py:input_messages"]
    SchemaRule["JsonSchemaStructuredOutput"] --> SchemaRoute["serve_structured_py:prepare_format"]
    TokenizerStream["TokenStreamBytes"] --> DetokRoute["serve_server_py:ByteTokenizer"]
    ParseRoute --> EngineCore["serve_server_py:StrataEngine"]
    SchemaRoute --> EngineCore
    DetokRoute --> EngineCore
```
Sources: [serve/responses.py:128-135](), [serve/structured.py:83-148](), [serve/server.py:23-26]()

---

