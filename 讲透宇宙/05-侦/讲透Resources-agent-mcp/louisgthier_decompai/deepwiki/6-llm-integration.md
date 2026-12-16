<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 6 LLM Integration · fetched 2026-11-16 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.py](src/main.py)
- [src/utils/__init__.py](src/utils/__init__.py)
- [src/utils/gradio_utils.py](src/utils/gradio_utils.py)
- [src/utils/llm.py](src/utils/llm.py)

</details>



## Purpose and Scope

This page documents how DecompAI integrates with Large Language Model (LLM) providers to power the binary analysis agent. It covers model configuration, API integration, token management, message validation, rate limiting, and streaming response handling.

For information about the overall agent architecture and how the LLM fits into the workflow, see [Core Architecture](#3). For details on how tools are bound to the LLM, see [Tool System Overview](#4.1). For the state management that flows through the LLM invocations, see [State Management](#3.2).

---

## Supported LLM Providers

DecompAI supports two LLM providers through LangChain's abstraction layer:

| Provider | Models Supported | LangChain Class | Configuration |
|----------|-----------------|-----------------|---------------|
| OpenAI | `gpt-4o`, `gpt-4o-mini`, `o1`, `o3`, `o4` series | `ChatOpenAI` | `OPENAI_API_KEY` |
| Google Gemini | `gemini-2.0`, `gemini-2.5-pro` | `ChatGoogleGenerativeAI` or `ChatOpenAI` (for 2.5) | `GEMINI_API_KEY` |

The model is selected via the `LLM_MODEL` environment variable, which defaults to `gpt-4o-mini` [src/main.py:55]().

**Sources:** [src/main.py:55-104]()

---

## Model Configuration and Initialization

### Configuration Flow

```mermaid
graph LR
    EnvFile[".env file"]
    Settings["settings (pydantic)"]
    ModelName["model_name variable"]
    APIKey["api_key"]
    
    EnvFile -->|"LLM_MODEL"| ModelName
    EnvFile -->|"OPENAI_API_KEY or GEMINI_API_KEY"| APIKey
    EnvFile -->|"other settings"| Settings
    
    ModelName -->|"contains 'gemini'?"| Decision{"Model Type"}
    Decision -->|"Yes"| GeminiConfig["Gemini Configuration"]
    Decision -->|"No"| OpenAIConfig["OpenAI Configuration"]
    
    GeminiConfig -->|"contains '2.5'?"| GeminiDecision{"Gemini Version"}
    GeminiDecision -->|"Yes"| ChatOpenAI["ChatOpenAI with Gemini base_url"]
    GeminiDecision -->|"No"| ChatGemini["ChatGoogleGenerativeAI"]
    
    OpenAIConfig --> ChatOpenAIStandard["ChatOpenAI"]
    
    APIKey --> ChatOpenAI
    APIKey --> ChatGemini
    APIKey --> ChatOpenAIStandard
    
    ChatOpenAI -->|"bind_tools"| BoundModel["model (bound to tools)"]
    ChatGemini -->|"bind_tools"| BoundModel
    ChatOpenAIStandard -->|"bind_tools"| BoundModel
```

### Model Initialization Logic

The model initialization logic branches based on the model name [src/main.py:69-103]():

**For Gemini Models:**
- API key comes from `GEMINI_API_KEY` environment variable
- Base URL is set to `https://generativelanguage.googleapis.com/v1beta/openai/`
- Gemini 2.5 uses `ChatOpenAI` with the Gemini base URL
- Earlier Gemini versions use `ChatGoogleGenerativeAI`
- `content_null_value` is set to `" "` to handle empty content fields

**For OpenAI Models:**
- API key comes from `OPENAI_API_KEY` environment variable
- Uses standard `ChatOpenAI` class
- For reasoning models (`o1`, `o3`, `o4` series), sets `reasoning_effort="low"`

### Common Configuration Parameters

All models are configured with:
- `streaming=True` - Enables token-by-token streaming responses
- `rate_limiter` - An `InMemoryRateLimiter` instance (see [Rate Limiting](#rate-limiting))
- `max_retries=10` - Number of retry attempts for failed API calls

**Sources:** [src/main.py:55-104]()

---

## Model Invocation Architecture

### The `call_model` Function

```mermaid
graph TB
    State["State (with messages)"]
    CallModel["call_model(state, config)"]
    Messages["messages list"]
    ModelBound["model.ainvoke(messages, config)"]
    RetryLoop["Retry loop (max 3)"]
    
    State -->|"extract"| Messages
    CallModel --> Messages
    Messages --> RetryLoop
    RetryLoop --> ModelBound
    
    ModelBound -->|"success"| Response["AIMessage response"]
    ModelBound -->|"RateLimitError"| Wait["asyncio.sleep(30)"]
    Wait --> RetryLoop
    
    Response -->|"content == ''"| SetContent["Set content to ' '"]
    SetContent --> UpdateState["state['messages'] = response"]
    Response -->|"content not empty"| UpdateState
    
    UpdateState --> ReturnState["return state"]
    
    RetryLoop -->|"3 failures"| Exception["Raise Exception"]
```

The `call_model` function [src/main.py:107-127]() is the core node in the LangGraph agent that invokes the LLM:

1. **Extract Messages**: Retrieves the message history from the state
2. **Invoke Model**: Calls `model.ainvoke(messages, config)` asynchronously
3. **Handle Empty Content**: If the response content is empty, sets it to a single space (prevents issues with some LLM providers)
4. **Retry Logic**: Implements manual retry logic for `RateLimitError` exceptions:
   - Waits 30 seconds between retries
   - Allows up to 3 retry attempts
   - Raises an exception if all retries fail
5. **Update State**: Appends the response message to the state and returns it

**Sources:** [src/main.py:107-127]()

---

## Message Flow Through the System

### LangChain Message Types

DecompAI uses LangChain's structured message types:

| Message Type | Role | Purpose | Key Fields |
|--------------|------|---------|------------|
| `SystemMessage` | System | Provides instructions to the LLM | `content` |
| `HumanMessage` | User | User queries and input | `content` |
| `AIMessage` | Assistant | LLM responses | `content`, `tool_calls` |
| `ToolMessage` | Tool | Results from tool execution | `content`, `tool_call_id`, `name` |

### Message Processing Flow

```mermaid
graph TB
    UserInput["User Input (Gradio)"]
    HumanMsg["HumanMessage created"]
    StateMessages["state['messages'].append(HumanMessage)"]
    
    GraphStream["graph.astream(state, config)"]
    
    PrepareMessages["prepare_messages(state)"]
    CallModel["call_model node"]
    ModelInvoke["model.ainvoke"]
    
    AIMsg["AIMessage (with tool_calls?)"]
    HasToolCalls{"Has tool_calls?"}
    
    ToolNode["ToolNode executes tools"]
    ToolMsg["ToolMessage results"]
    
    BackToModel["Return to call_model"]
    FinalResponse["Final AIMessage (no tool_calls)"]
    StreamToUI["Stream to Gradio UI"]
    
    UserInput --> HumanMsg
    HumanMsg --> StateMessages
    StateMessages --> GraphStream
    
    GraphStream --> PrepareMessages
    PrepareMessages --> CallModel
    CallModel --> ModelInvoke
    
    ModelInvoke --> AIMsg
    AIMsg --> HasToolCalls
    
    HasToolCalls -->|"Yes"| ToolNode
    ToolNode --> ToolMsg
    ToolMsg --> BackToModel
    BackToModel --> CallModel
    
    HasToolCalls -->|"No"| FinalResponse
    FinalResponse --> StreamToUI
```

### Message Preparation

The `prepare_messages` function [src/main.py:212-217]() is called before invoking the LLM:

- For Gemini models, ensures all `AIMessage` instances have non-empty content (sets to `" "` if empty)
- Returns the messages list from the state
- This preprocessing prevents API errors with certain LLM providers

**Sources:** [src/main.py:6-8](), [src/main.py:212-217](), [src/main.py:415-532]()

---

## Token Management and Context Validation

### Context Length Determination

The `get_context_length` function [src/utils/llm.py:4-19]() returns the maximum context window size for different models:

| Model Pattern | Context Length | Notes |
|---------------|----------------|-------|
| `gpt-4o` | 128,000 tokens | Default for OpenAI models |
| `gemini-2.0` | 1,000,000 tokens | Significantly larger context |
| Other | 128,000 tokens | Fallback default |

This context length is stored in the state as `model_context_length` [src/main.py:59]() and used throughout the system to validate whether content fits within the model's limits.

### Token Counting with Tiktoken

```mermaid
graph LR
    Text["Text to analyze"]
    CountTokens["count_tokens(text)"]
    TiktokenCache["model_tokenizer (global cache)"]
    
    Text --> CountTokens
    CountTokens --> CheckCache{"tokenizer cached?"}
    
    CheckCache -->|"No"| InitTiktoken["tiktoken.encoding_for_model('gpt-4o-mini')"]
    InitTiktoken --> CacheTokenizer["Store in model_tokenizer"]
    CacheTokenizer --> Encode["tokenizer.encode(text)"]
    
    CheckCache -->|"Yes"| Encode
    
    Encode --> Length["len(encoded)"]
    Length --> Return["Return token count"]
```

The `count_tokens` function [src/utils/llm.py:21-37]():

1. **Lazy Initialization**: Uses a global `model_tokenizer` variable that's initialized on first use
2. **Tokenizer Selection**: Currently uses `tiktoken.encoding_for_model("gpt-4o-mini")` (TODO: support other models)
3. **Encoding**: Encodes the text and returns the length of the token list

**Usage Example:**
When a binary is uploaded, the disassembled code is tokenized to determine if it fits within half the model's context length [src/main.py:314-363]():
- If it fits: The full disassembly is included in the conversation
- If it doesn't fit: Only a summary is included instead

**Sources:** [src/utils/llm.py:4-37](), [src/main.py:59](), [src/main.py:314-363]()

---

## Message History Validation

### Tool Call Integrity Checking

The `validate_messages_history` function [src/utils/llm.py:39-68]() ensures that every tool call in the message history has a corresponding result. This is critical for maintaining conversation integrity with the LLM.

```mermaid
graph TB
    Messages["messages list"]
    ValidateFunc["validate_messages_history(messages)"]
    
    ExtractToolCalls["Extract all tool_calls from AIMessages"]
    ExtractToolResults["Extract all tool_call_ids from ToolMessages"]
    
    FindOrphans["Find tool_calls without results"]
    
    FilterAIMessages["For each AIMessage:"]
    RemoveOrphans["Filter out tool_calls without results"]
    UpdateMessage["message.tool_calls = filtered_tool_calls"]
    
    ReturnClean["Return cleaned messages"]
    
    Messages --> ValidateFunc
    ValidateFunc --> ExtractToolCalls
    ValidateFunc --> ExtractToolResults
    
    ExtractToolCalls --> FindOrphans
    ExtractToolResults --> FindOrphans
    
    FindOrphans --> FilterAIMessages
    FilterAIMessages --> RemoveOrphans
    RemoveOrphans --> UpdateMessage
    UpdateMessage --> ReturnClean
```

### Validation Algorithm

The validation process [src/utils/llm.py:39-68]():

1. **Collect All Tool Calls**: Extracts `tool_calls` from all `AIMessage` instances
2. **Collect Tool Call IDs with Results**: Builds a set of `tool_call_id` values from all `ToolMessage` instances
3. **Identify Orphaned Tool Calls**: Finds tool calls whose IDs don't have corresponding results
4. **Clean AIMessages**: Removes orphaned tool calls from `AIMessage.tool_calls` arrays
5. **Return Cleaned Messages**: Returns the validated message list

**When It's Used:**
- Called before every agent invocation in `process_request` [src/main.py:432]()
- Prevents LLM API errors that occur when tool calls don't have results
- Maintains message history integrity across session saves/loads

**Sources:** [src/utils/llm.py:39-68](), [src/main.py:432]()

---

## Rate Limiting

### InMemoryRateLimiter Configuration

DecompAI uses LangChain's `InMemoryRateLimiter` [src/main.py:61-65]() to throttle API requests:

```python
rate_limiter = InMemoryRateLimiter(
    requests_per_second=0.20,      # One request every 5 seconds
    check_every_n_seconds=0.25,    # Check eligibility every 250ms
    max_bucket_size=14,            # Maximum burst size
)
```

### Rate Limiting Parameters

| Parameter | Value | Effect |
|-----------|-------|--------|
| `requests_per_second` | 0.20 | Only 1 request per 5 seconds allowed |
| `check_every_n_seconds` | 0.25 | Wake up 4 times per second to check eligibility |
| `max_bucket_size` | 14 | Allows bursts of up to 14 requests |

### Integration with Models

The rate limiter is passed to the LLM initialization [src/main.py:74-102]():
- OpenAI models: `ChatOpenAI(..., rate_limiter=rate_limiter)`
- Gemini models: `ChatGoogleGenerativeAI(..., rate_limiter=rate_limiter)`

The rate limiter operates transparently:
- API calls are automatically throttled
- The agent will pause before making requests if the limit is reached
- No explicit rate limit handling is needed in application code

**Sources:** [src/main.py:61-65](), [src/main.py:74-102]()

---

## Streaming Responses

### Streaming Architecture

```mermaid
graph TB
    ProcessRequest["process_request (async generator)"]
    GraphStream["graph.astream(state, config)"]
    StreamMode["stream_mode=['messages', 'values', 'custom']"]
    
    Tuple["(stream_mode, data) tuple"]
    
    ModeCheck{"stream_mode?"}
    
    ValuesMode["'values'"]
    UpdateState["state = data"]
    
    MessagesMode["'messages'"]
    MessageData["(msg, metadata)"]
    
    AIChunk["AIMessageChunk?"]
    ToolChunk["ToolMessageChunk?"]
    ToolMessage["ToolMessage?"]
    
    AppendHistory["Append/Update history"]
    YieldHistory["yield history"]
    
    ProcessRequest --> GraphStream
    GraphStream --> StreamMode
    StreamMode --> Tuple
    
    Tuple --> ModeCheck
    
    ModeCheck --> ValuesMode
    ValuesMode --> UpdateState
    
    ModeCheck --> MessagesMode
    MessagesMode --> MessageData
    
    MessageData --> AIChunk
    MessageData --> ToolChunk
    MessageData --> ToolMessage
    
    AIChunk --> AppendHistory
    ToolChunk --> AppendHistory
    ToolMessage --> AppendHistory
    
    AppendHistory --> YieldHistory
    YieldHistory --> GradioUI["Gradio ChatInterface"]
```

### The `process_request` Function

The `process_request` function [src/main.py:415-532]() implements streaming as an async generator:

**Stream Modes:**
1. **`"values"`** - Complete state updates (used to update the state object)
2. **`"messages"`** - Individual message chunks as they're generated
3. **`"custom"`** - Custom events (currently for future tool streaming support)

### Message Chunk Processing

**AIMessageChunk Handling** [src/main.py:468-500]():
- First chunk creates a new message in history
- Subsequent chunks append content to the last message
- Tool calls are extracted and displayed separately

**ToolMessageChunk Handling** [src/main.py:515-522]():
- First chunk creates a new tool result message
- Subsequent chunks append to the tool result content
- Uses `parent_id` metadata to link results to tool calls

**ToolMessage Handling** [src/main.py:523-527]():
- Complete tool results are appended to history
- Includes tool name and links to the originating tool call

### Streaming to Gradio

```mermaid
graph LR
    AsyncGenerator["process_request yields chunks"]
    GradioHistory["history list (dicts/ChatMessages)"]
    GradioDisplay["Gradio ChatInterface display"]
    
    AsyncGenerator -->|"yield history"| GradioHistory
    GradioHistory --> GradioDisplay
    
    GradioDisplay --> UserSees["User sees real-time updates"]
```

The generator yields `history[history_length_before_assistant:]` [src/main.py:529-532](), which contains only the new messages since the user's input. Gradio's `ChatInterface` automatically handles these incremental updates, providing real-time streaming to the browser.

**Sources:** [src/main.py:415-532](), [src/main.py:534-541]()

---

## Configuration Reference

### Environment Variables

| Variable | Required | Default | Purpose |
|----------|----------|---------|---------|
| `LLM_MODEL` | No | `gpt-4o-mini` | Model name to use |
| `OPENAI_API_KEY` | For OpenAI | - | OpenAI API authentication |
| `GEMINI_API_KEY` | For Gemini | - | Google Gemini API authentication |

### Model-Specific Quirks

**Gemini Models:**
- Empty content fields must be set to a single space `" "` [src/main.py:72]()
- Message preparation enforces this in `prepare_messages` [src/main.py:212-217]()
- Version 2.5 uses `ChatOpenAI` with a custom base URL [src/main.py:74-82]()

**OpenAI Reasoning Models (o1, o3, o4):**
- Require `reasoning_effort="low"` parameter [src/main.py:101]()
- Automatically detected by model name pattern matching

**Sources:** [src/main.py:55-104](), [src/main.py:212-217]()

---

## Integration Points

### Tool Binding

The model is bound to all available tools using LangChain's `bind_tools` method [src/main.py:104]():

```python
model = model.bind_tools(all_tools)
```

This enables the LLM to:
- See tool schemas and descriptions in its context
- Generate structured tool calls in its responses
- Understand tool parameters and return types

For detailed information on the tool system, see [Tool System Overview](#4.1).

### LangGraph Agent Integration

The bound model is passed to `create_react_agent` [src/main.py:220](), which creates a ReAct-style agent that:
- Uses the model for reasoning
- Automatically routes to tools when the model generates tool calls
- Manages the conversation loop

For details on the agent architecture, see [LangGraph Agent System](#3.1).

**Sources:** [src/main.py:104](), [src/main.py:220]()

---

