<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 6 Input Processing Pipeline · fetched 2026-11-19 -->

# Input Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/model.rs](src/client/model.rs)
- [src/config/input.rs](src/config/input.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/serve.rs](src/serve.rs)

</details>



This page documents the input processing pipeline in aichat, which transforms user input from diverse sources (text, files, URLs, external commands, protocol paths, last AI reply) into API-ready message structures. The pipeline handles document loading, media encoding, RAG context enhancement, and token limit validation before sending requests to LLM providers.

For information about how RAG search enhances input with document context, see [RAG System](#9). For details on message rendering and output display, see [Rendering and Output System](#10). For agent-specific input handling, see [AI Agents](#8).

## Input Structure and Core Responsibilities

The `Input` struct [src/config/input.rs:18-34]() serves as the central data structure for all user input throughout the system. It encapsulates the original user text, loaded documents, media files, RAG context patches, tool call history, and role configuration.

```rust
pub struct Input {
    config: GlobalConfig,
    text: String,                           // Processed text content
    raw: (String, Vec<String>),            // Original text + file paths
    patched_text: Option<String>,           // RAG-enhanced text
    last_reply: Option<String>,             // Previous AI response
    continue_output: Option<String>,        // For multi-turn continuations
    regenerate: bool,                       // Regeneration flag
    medias: Vec<String>,                    // Base64 data URLs
    data_urls: HashMap<String, String>,     // Hash -> original path mapping
    tool_calls: Option<MessageContentToolCalls>,  // Tool execution results
    role: Role,                             // Active role configuration
    rag_name: Option<String>,               // Active RAG name
    with_session: bool,                     // Session context flag
    with_agent: bool,                       // Agent context flag
}
```

The `Input` struct provides several key operations:

- **Construction**: `from_str()` for plain text, `from_files()` for multi-source input
- **RAG Enhancement**: `use_embeddings()` patches input with retrieved documents
- **Message Building**: `build_messages()` constructs the final message list
- **Client Preparation**: `prepare_completion_data()` creates API request data
- **Tool Integration**: `merge_tool_results()` combines tool execution outputs

**Sources:** [src/config/input.rs:18-375]()

## Input Construction Flow

The following diagram shows the complete flow from user input to Input object creation:

```mermaid
graph TB
    subgraph "Input Construction Entry Points"
        from_str["Input::from_str<br/>(Plain text only)"]
        from_files["Input::from_files<br/>(Multi-source)"]
        from_files_spinner["Input::from_files_with_spinner<br/>(With progress indicator)"]
    end
    
    subgraph "Path Resolution"
        resolve_paths["resolve_paths()<br/>Categorize input sources"]
        
        raw_paths["raw_paths: Vec&lt;String&gt;<br/>(For display)"]
        local_paths["local_paths: Vec&lt;String&gt;<br/>(File system)"]
        remote_urls["remote_urls: Vec&lt;String&gt;<br/>(HTTP/HTTPS)"]
        external_cmds["external_cmds: Vec&lt;String&gt;<br/>(Backtick-wrapped)"]
        protocol_paths["protocol_paths: Vec&lt;String&gt;<br/>(loader:resource)"]
        with_last_reply["with_last_reply: bool<br/>(%% reference)"]
    end
    
    subgraph "Document Loading"
        load_documents["load_documents()"]
        
        expand_glob["expand_glob_paths<br/>(Wildcard expansion)"]
        load_file["load_file<br/>(Document loaders)"]
        read_media["read_media_to_data_url<br/>(Base64 encoding)"]
        fetch_url["fetch_with_loaders<br/>(Remote fetching)"]
        run_cmd["duct::cmd<br/>(Shell execution)"]
        load_protocol["load_protocol_path<br/>(Protocol handlers)"]
    end
    
    subgraph "Content Aggregation"
        aggregate["Text Aggregation"]
        media_list["medias: Vec&lt;String&gt;"]
        data_url_map["data_urls: HashMap"]
        documents["documents: Vec"]
    end
    
    subgraph "Input Object"
        input_obj["Input struct<br/>Ready for processing"]
    end
    
    from_str --> input_obj
    from_files --> resolve_paths
    from_files_spinner --> from_files
    
    resolve_paths --> raw_paths
    resolve_paths --> local_paths
    resolve_paths --> remote_urls
    resolve_paths --> external_cmds
    resolve_paths --> protocol_paths
    resolve_paths --> with_last_reply
    
    local_paths --> load_documents
    remote_urls --> load_documents
    external_cmds --> load_documents
    protocol_paths --> load_documents
    
    load_documents --> expand_glob
    load_documents --> run_cmd
    
    expand_glob --> load_file
    expand_glob --> read_media
    
    load_documents --> fetch_url
    load_documents --> load_protocol
    
    load_file --> documents
    read_media --> media_list
    fetch_url --> documents
    run_cmd --> documents
    load_protocol --> documents
    
    documents --> aggregate
    media_list --> aggregate
    aggregate --> data_url_map
    
    with_last_reply --> aggregate
    aggregate --> input_obj
```

**Sources:** [src/config/input.rs:37-137](), [src/config/input.rs:397-503]()

## Six Input Source Types

The `resolve_paths` function [src/config/input.rs:397-439]() categorizes input paths into six distinct types:

| Source Type | Syntax | Detection Logic | Example |
|-------------|--------|-----------------|---------|
| **Plain Text** | Direct string | N/A (from_str) | `"What is Rust?"` |
| **Last AI Reply** | `%%` | Exact match `"%%"` | `%% -- summarize this` |
| **External Command** | `` `command` `` | Starts with `` ` `` and ends with `` ` `` | `` `ls -la` `` |
| **Remote URL** | `http(s)://...` | `is_url(&path)` | `https://example.com/doc.pdf` |
| **Protocol Path** | `loader:resource` | `is_loader_protocol()` | `jina:https://example.com` |
| **Local File** | `/path/to/file` or `~/file` | Everything else | `~/docs/*.md` |

### Last Reply Reference (`%%`)

When the user includes `%%` in their input, the system retrieves the last AI response from `config.last_message` and appends it to the input text [src/config/input.rs:80-94](). This enables users to reference previous responses without copying text manually.

### External Command Execution

Commands wrapped in backticks are executed via the shell using `duct::cmd` [src/config/input.rs:456-463](). The command output (stdout + stderr) is captured and included as document content:

```rust
let output = duct::cmd(&SHELL.cmd, &[&SHELL.arg, &cmd])
    .stderr_to_stdout()
    .unchecked()
    .read()
    .unwrap_or_else(|err| err.to_string());
files.push(("CMD", cmd, output));
```

### Protocol Paths and Document Loaders

Protocol paths use the syntax `loader:resource`, where `loader` is a registered document loader defined in `config.document_loaders` [src/config/mod.rs:137](). For example, `jina:https://example.com` uses the `jina` loader to fetch and process the URL. The `load_protocol_path` function [src/config/input.rs:492-500]() delegates to the appropriate loader implementation.

**Sources:** [src/config/input.rs:397-439](), [src/config/input.rs:441-503]()

## Document Loading Pipeline

The following diagram details the document loading process for each input source type:

```mermaid
graph TB
    subgraph "Local File Processing"
        glob["expand_glob_paths<br/>(Wildcard matching)"]
        check_image["is_image()<br/>Check extension"]
        
        read_file["load_file()<br/>Apply document loader"]
        encode_media["read_media_to_data_url()<br/>Base64 + MIME type"]
        
        glob --> check_image
        check_image -->|Image| encode_media
        check_image -->|Document| read_file
    end
    
    subgraph "Remote URL Processing"
        fetch["fetch_with_loaders()"]
        determine_type["Determine content type<br/>by extension"]
        
        fetch --> determine_type
        determine_type -->|MEDIA_URL_EXTENSION| encode_url_media["Store as data URL"]
        determine_type -->|Other| store_doc["Store as document"]
    end
    
    subgraph "External Command Processing"
        execute["duct::cmd()"]
        capture["Capture stdout + stderr"]
        
        execute --> capture
    end
    
    subgraph "Protocol Path Processing"
        parse_protocol["Parse loader:resource"]
        invoke_loader["Invoke registered loader"]
        
        parse_protocol --> invoke_loader
    end
    
    subgraph "Output Collections"
        files["files: Vec&lt;(kind, path, contents)&gt;"]
        medias["medias: Vec&lt;String&gt;<br/>(Base64 data URLs)"]
        data_urls["data_urls: HashMap&lt;hash, path&gt;"]
    end
    
    read_file --> files
    encode_media --> medias
    encode_media --> data_urls
    store_doc --> files
    encode_url_media --> medias
    encode_url_media --> data_urls
    capture --> files
    invoke_loader --> files
```

### Media File Handling

Images (png, jpeg, jpg, webp, gif) are converted to base64-encoded data URLs [src/config/input.rs:523-540](). The system:

1. Detects image files by extension using `is_image()` [src/config/input.rs:517-521]()
2. Reads the binary content
3. Determines MIME type from extension
4. Base64-encodes the content
5. Constructs a data URL: `data:{mime_type};base64,{encoded_image}`
6. Stores the hash-to-path mapping for display purposes

The `data_urls` HashMap [src/config/input.rs:28]() maps SHA256 hashes of data URLs back to their original file paths, enabling user-friendly display in the UI via `resolve_data_url()` [src/config/input.rs:505-515]().

### Glob Expansion

Local file paths support glob patterns (e.g., `*.md`, `**/*.txt`). The `expand_glob_paths` function (referenced in utils) recursively expands wildcards and returns all matching file paths [src/config/input.rs:465]().

**Sources:** [src/config/input.rs:441-503](), [src/config/input.rs:517-540]()

## RAG Context Enhancement

The `use_embeddings` method [src/config/input.rs:195-206]() integrates Retrieval Augmented Generation by searching the active RAG corpus and patching the input text with relevant document excerpts:

```mermaid
graph LR
    input_text["Input text"]
    check_rag{"Active RAG<br/>exists?"}
    search["Config::search_rag()<br/>Hybrid search + reranking"]
    patch["patched_text<br/>(RAG template filled)"]
    skip["No patching"]
    
    input_text --> check_rag
    check_rag -->|Yes| search
    check_rag -->|No| skip
    search --> patch
```

The RAG template [src/config/mod.rs:75-92]() wraps the original query with retrieved context:

```xml
<context>
__CONTEXT__
</context>

<rules>
- If you don't know, just say so.
- If you are not sure, ask for clarification.
...
</rules>

<user_query>
__INPUT__
</user_query>
```

The `patched_text` field stores this enhanced input, while the original `text` field remains unchanged. The `text()` method [src/config/input.rs:151-156]() returns `patched_text` if available, otherwise `text`.

**Sources:** [src/config/input.rs:195-206](), [src/config/mod.rs:75-92]()

## Message Building Architecture

The `build_messages` method [src/config/input.rs:252-265]() constructs the final message list that will be sent to the LLM API. The message structure depends on whether a session or agent is active:

```mermaid
graph TB
    build_messages["Input::build_messages()"]
    
    check_session{"with_session<br/>flag set?"}
    check_tool{"tool_calls<br/>present?"}
    
    session_build["session.build_messages(input)"]
    role_build["role.build_messages(input)"]
    
    append_tool["Append MessageContent::ToolCalls"]
    final_msgs["Final message list"]
    
    build_messages --> check_session
    check_session -->|Yes| session_build
    check_session -->|No| role_build
    
    session_build --> check_tool
    role_build --> check_tool
    
    check_tool -->|Yes| append_tool
    check_tool -->|No| final_msgs
    append_tool --> final_msgs
```

### Message Construction Logic

The message building process follows this hierarchy:

1. **Session Messages** [src/config/input.rs:253-254](): If `with_session` is true, `session.build_messages()` constructs messages from the session history, incorporating the current input
2. **Role Messages** [src/config/input.rs:256](): Otherwise, `role.build_messages()` constructs messages based on the role's system prompt and the current input
3. **Tool Call Appending** [src/config/input.rs:258-263](): If `tool_calls` is present, an assistant message with `MessageContent::ToolCalls` is appended

### Tool Result Integration

The `merge_tool_results` method [src/config/input.rs:212-220]() combines function execution outputs with the input:

```rust
pub fn merge_tool_results(mut self, output: String, tool_results: Vec<ToolResult>) -> Self {
    match self.tool_calls.as_mut() {
        Some(exist_tool_results) => {
            exist_tool_results.merge(tool_results, output);
        }
        None => self.tool_calls = Some(MessageContentToolCalls::new(tool_results, output)),
    }
    self
}
```

This enables recursive tool calling where the LLM can request multiple function executions across turns. See [Recursive Tool Calling Flow](#12) for details.

**Sources:** [src/config/input.rs:252-265](), [src/config/input.rs:212-220]()

## Token Management and Validation

The `prepare_completion_data` method [src/config/input.rs:233-250]() creates the API request data with token limit validation:

```mermaid
graph TB
    prepare["prepare_completion_data()"]
    
    build["build_messages()"]
    patch["patch_messages()<br/>Model-specific adjustments"]
    guard["model.guard_max_input_tokens()"]
    
    check_limit{"total_tokens >=<br/>max_input_tokens?"}
    
    create_data["Create ChatCompletionsData"]
    error["Bail: Exceed max_input_tokens"]
    
    prepare --> build
    build --> patch
    patch --> guard
    
    guard --> check_limit
    check_limit -->|No| create_data
    check_limit -->|Yes| error
    
    create_data --> temperature["Apply temperature"]
    create_data --> top_p["Apply top_p"]
    create_data --> functions["Select functions"]
    create_data --> stream["Set stream flag"]
```

### Token Calculation

The `Model::total_tokens` method [src/client/model.rs:271-282]() calculates the total token count for a message list:

```rust
pub fn total_tokens(&self, messages: &[Message]) -> usize {
    if messages.is_empty() {
        return 0;
    }
    let num_messages = messages.len();
    let message_tokens = self.messages_tokens(messages);
    if messages[num_messages - 1].role.is_user() {
        num_messages * PER_MESSAGES_TOKENS + message_tokens
    } else {
        (num_messages - 1) * PER_MESSAGES_TOKENS + message_tokens
    }
}
```

The calculation includes:
- Per-message overhead: `PER_MESSAGES_TOKENS = 5` [src/client/model.rs:15]()
- Message content tokens (estimated via `estimate_token_length`)
- Basis tokens: `BASIS_TOKENS = 2` [src/client/model.rs:16]()

For assistant messages (except the last one), the system strips `` tags before counting tokens [src/client/model.rs:241-243](), as these are not typically sent to the API.

### Token Limit Enforcement

The `guard_max_input_tokens` method [src/client/model.rs:284-292]() enforces the model's maximum input token limit:

```rust
pub fn guard_max_input_tokens(&self, messages: &[Message]) -> Result<()> {
    let total_tokens = self.total_tokens(messages) + BASIS_TOKENS;
    if let Some(max_input_tokens) = self.data.max_input_tokens {
        if total_tokens >= max_input_tokens {
            bail!("Exceed max_input_tokens limit")
        }
    }
    Ok(())
}
```

If the limit is exceeded, the request fails with an error. Session compression [src/config/mod.rs:1224-1285]() can reduce message count when thresholds are reached.

**Sources:** [src/config/input.rs:233-250](), [src/client/model.rs:271-292](), [src/client/model.rs:234-269]()

## Client Creation and API Invocation

The `create_client` method [src/config/input.rs:222-224]() instantiates the appropriate client implementation based on the active model:

```rust
pub fn create_client(&self) -> Result<Box<dyn Client>> {
    init_client(&self.config, Some(self.role().model().clone()))
}
```

The `init_client` function [src/client/mod.rs]() (referenced but not shown) uses the model's `client_name` to dispatch to the correct provider implementation (OpenAI, Gemini, Claude, etc.). See [LLM Client System](#7) for details on the client abstraction.

The `fetch_chat_text` helper [src/config/input.rs:226-231]() provides a simple interface for non-streaming text retrieval:

```rust
pub async fn fetch_chat_text(&self) -> Result<String> {
    let client = self.create_client()?;
    let text = client.chat_completions(self.clone()).await?.text;
    let text = strip_think_tag(&text).to_string();
    Ok(text)
}
```

This is used internally for session compression [src/config/mod.rs:1273]() and autonaming [src/config/mod.rs:1332]().

**Sources:** [src/config/input.rs:222-231]()

## Integration with Operational Modes

The Input processing pipeline integrates differently across the three operational modes:

### CMD Mode

In CMD mode [src/main.rs]() (referenced), the flow is:

1. Parse CLI arguments to extract text and file paths
2. Call `Input::from_files_with_spinner()` [src/config/input.rs:124-137]() with abort signal
3. Apply RAG enhancement via `use_embeddings()` if RAG is active
4. Call `input.prepare_completion_data()` to create API request
5. Send request via client
6. Render output directly to stdout

### REPL Mode

In REPL mode [src/repl/mod.rs]() (referenced), the flow is:

1. Parse user input line to distinguish commands from natural language
2. For natural language, split text and file paths
3. Call `Input::from_files()` or `Input::from_str()`
4. Apply RAG enhancement
5. Build messages with session history if applicable
6. Stream response and update session state

### Server Mode

In server mode [src/serve.rs:261-468](), the flow is:

1. Parse HTTP request body to extract messages and parameters
2. Use `parse_messages()` [src/serve.rs:816-914]() to convert JSON to `Message` structs
3. Create `ChatCompletionsData` directly (bypassing Input construction)
4. Build client and invoke API
5. Return SSE stream or JSON response

Server mode doesn't use the full Input pipeline because it receives pre-structured messages from HTTP clients. However, the RAG search endpoint [src/serve.rs:236-259]() does create an Input object internally.

**Sources:** [src/config/input.rs:124-137](), [src/serve.rs:261-468](), [src/serve.rs:816-914]()

## Input Metadata and Display

The Input struct maintains several fields for display and debugging purposes:

### Raw Input Tracking

The `raw` field [src/config/input.rs:22]() stores the original text and file paths as `(String, Vec<String>)`. The `raw()` method [src/config/input.rs:323-336]() reconstructs the user's original input string:

```rust
pub fn raw(&self) -> String {
    let (text, files) = &self.raw;
    let mut segments = files.to_vec();
    if !segments.is_empty() {
        segments.insert(0, ".file".into());
    }
    if !text.is_empty() {
        if !segments.is_empty() {
            segments.push("--".into());
        }
        segments.push(text.clone());
    }
    segments.join(" ")
}
```

This enables session replay and history display.

### Input Summary

The `summary()` method [src/config/input.rs:299-321]() creates a truncated version of the input text for display:

- Replaces control characters with spaces
- Calculates visual width using `unicode_width::UnicodeWidthStr`
- Truncates to `SUMMARY_MAX_WIDTH = 80` characters with "..." suffix if needed
- Handles CJK characters correctly

### Render Method

The `render()` method [src/config/input.rs:338-355]() creates a display-friendly string that shows both media files and text:

```rust
pub fn render(&self) -> String {
    let text = self.text();
    if self.medias.is_empty() {
        return text;
    }
    let tail_text = if text.is_empty() {
        String::new()
    } else {
        format!(" -- {text}")
    };
    let files: Vec<String> = self
        .medias
        .iter()
        .cloned()
        .map(|url| resolve_data_url(&self.data_urls, url))
        .collect();
    format!(".file {}{}", files.join(" "), tail_text)
}
```

This converts data URLs back to file paths for readability.

**Sources:** [src/config/input.rs:299-355]()

## Message Content Construction

The `message_content()` method [src/config/input.rs:357-374]() constructs the appropriate `MessageContent` enum variant:

```mermaid
graph LR
    message_content["message_content()"]
    
    check_media{"medias<br/>empty?"}
    
    text_only["MessageContent::Text"]
    array_content["MessageContent::Array"]
    
    build_parts["Build MessageContentPart list"]
    add_images["Add ImageUrl parts"]
    add_text["Prepend Text part if non-empty"]
    
    message_content --> check_media
    check_media -->|Yes| text_only
    check_media -->|No| array_content
    
    array_content --> add_images
    add_images --> add_text
    add_text --> build_parts
```

For vision models, this creates an array of parts with both text and images:

```rust
let mut list: Vec<MessageContentPart> = self
    .medias
    .iter()
    .cloned()
    .map(|url| MessageContentPart::ImageUrl {
        image_url: ImageUrl { url },
    })
    .collect();
if !self.text.is_empty() {
    list.insert(0, MessageContentPart::Text { text: self.text() });
}
MessageContent::Array(list)
```

This structure matches the format expected by vision-capable models like GPT-4 Vision, Claude 3, and Gemini.

**Sources:** [src/config/input.rs:357-374]()

## Complete Pipeline Diagram

This comprehensive diagram shows the entire input processing flow from user input to API call:

```mermaid
graph TB
    subgraph "User Input"
        text_input["Plain text"]
        file_paths["File paths"]
        cli_args["CLI arguments"]
        repl_line["REPL input line"]
        http_body["HTTP request body"]
    end
    
    subgraph "Input Construction"
        from_str["Input::from_str()"]
        from_files["Input::from_files()"]
        parse_msg["parse_messages()"]
    end
    
    subgraph "Document Processing"
        resolve["resolve_paths()"]
        load["load_documents()"]
        aggregate["Aggregate text + media"]
    end
    
    subgraph "Context Enhancement"
        check_rag{"RAG active?"}
        use_embed["use_embeddings()"]
        search["RAG search"]
        patch_input["Patch text"]
    end
    
    subgraph "Message Construction"
        build_msg["build_messages()"]
        check_session{"Session active?"}
        session_msgs["session.build_messages()"]
        role_msgs["role.build_messages()"]
        append_tools["Append tool calls"]
    end
    
    subgraph "API Preparation"
        prepare["prepare_completion_data()"]
        patch_msg["patch_messages()"]
        guard["guard_max_input_tokens()"]
        create_data["ChatCompletionsData"]
    end
    
    subgraph "Client Execution"
        create_client["create_client()"]
        init_client["init_client()"]
        api_call["client.chat_completions()"]
    end
    
    text_input --> from_str
    file_paths --> from_files
    cli_args --> from_files
    repl_line --> from_files
    http_body --> parse_msg
    
    from_str --> aggregate
    from_files --> resolve
    resolve --> load
    load --> aggregate
    
    aggregate --> check_rag
    check_rag -->|Yes| use_embed
    check_rag -->|No| build_msg
    use_embed --> search
    search --> patch_input
    patch_input --> build_msg
    
    build_msg --> check_session
    check_session -->|Yes| session_msgs
    check_session -->|No| role_msgs
    session_msgs --> append_tools
    role_msgs --> append_tools
    
    append_tools --> prepare
    prepare --> patch_msg
    patch_msg --> guard
    guard --> create_data
    
    create_data --> create_client
    create_client --> init_client
    init_client --> api_call
    
    parse_msg --> create_data
```

**Sources:** [src/config/input.rs:1-541](), [src/serve.rs:261-468]()

---

