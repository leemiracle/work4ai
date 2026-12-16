<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 7 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run.py](run.py)
- [src/__init__.py](src/__init__.py)
- [src/main.py](src/main.py)

</details>



This document describes the Gradio-based web interface that provides user interaction with the DecompAI binary analysis agent. It covers the interface components, binary upload and initialization flow, and the streaming chat interaction mechanism.

For information about the underlying agent system that processes user requests, see [LangGraph Agent System](#3.1). For details on session persistence and management, see [Session Management](#3.3).

---

## Interface Architecture Overview

The user interface is built using Gradio's `Blocks` and `ChatInterface` components. The interface runs as a web application on port 7860 (configurable via `settings.GRADIO_SERVER_PORT`) and provides a chat-based interaction model for binary analysis tasks.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Gradio Blocks Container"
        DemoBlock["demo_block()<br/>Main UI layout function"]
        
        subgraph "UI Components"
            FileInput["gr.File<br/>Binary file upload"]
            ChatInterface["gr.ChatInterface<br/>Chat interaction"]
            EraseButton["gr.Button<br/>'Erase Session'"]
            Markdown["gr.Markdown<br/>Instructions"]
        end
        
        subgraph "State Components"
            GradioState["gr.State<br/>gradio_state<br/>Stores State TypedDict"]
            UserID["gr.State<br/>user_id<br/>Thread identifier"]
        end
        
        subgraph "ChatInterface Internals"
            Chatbot["chatbot<br/>Message display"]
            Textbox["textbox<br/>User input"]
        end
    end
    
    subgraph "Event Handlers"
        StartSession["start_session()<br/>Binary upload handler"]
        ProcessRequest["process_request()<br/>Message processing"]
        EraseSession["erase_gradio_session()<br/>Session reset"]
    end
    
    subgraph "Backend Integration"
        Graph["LangGraph graph<br/>Agent workflow"]
        SaveState["save_state()<br/>State persistence"]
        LoadState["load_state()<br/>State restoration"]
    end
    
    DemoBlock --> FileInput
    DemoBlock --> ChatInterface
    DemoBlock --> EraseButton
    DemoBlock --> Markdown
    DemoBlock --> GradioState
    DemoBlock --> UserID
    
    ChatInterface --> Chatbot
    ChatInterface --> Textbox
    
    FileInput -->|upload event| StartSession
    Textbox -->|submit| ProcessRequest
    EraseButton -->|click| EraseSession
    
    StartSession --> LoadState
    StartSession --> SaveState
    StartSession --> GradioState
    
    ProcessRequest --> GradioState
    ProcessRequest --> Graph
    ProcessRequest --> SaveState
    
    EraseSession --> GradioState
    EraseSession --> StartSession
```

**Sources:** [src/main.py:234-587](), [run.py:1-12]()

The interface uses custom CSS to optimize the chat layout:

```css
.contain { display: flex; flex-direction: column; }
#component-0 { height: 100%; }
#chatbot { flex-grow: 1; overflow: auto;}
```

This ensures the chatbot component grows to fill available space and scrolls independently.

**Sources:** [src/main.py:228-232]()

---

## File Upload Component

The file upload mechanism uses Gradio's `gr.File` component configured for single binary file uploads.

### Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `label` | "Upload a Binary File" | User-facing label |
| `file_types` | `["file"]` | Accepts any file type |
| `file_count` | `"single"` | Only one file at a time |
| `type` | `"filepath"` | Returns file path string |
| `height` | `"15vh"` | Fixed height for layout |

**Sources:** [src/main.py:259-265]()

### Upload Event Flow

```mermaid
sequenceDiagram
    participant User
    participant FileInput as "gr.File<br/>file_input"
    participant StartSession as "start_session()"
    participant Utils as "utils module"
    participant LoadState as "load_state()"
    participant ToolNode as "tool_node"
    participant SaveState as "save_state()"
    participant Chatbot as "ChatInterface.chatbot"
    
    User->>FileInput: Upload binary file
    FileInput->>StartSession: Trigger upload event<br/>(file, chatbot, erase_button)
    StartSession->>Utils: create_session_for_binary(file)
    Utils-->>StartSession: session_path
    StartSession->>LoadState: load_state(session_path)
    
    alt State exists
        LoadState-->>StartSession: Existing state dict
    else No state
        LoadState-->>StartSession: None
        StartSession->>Utils: disassemble_binary(binary_path)
        Utils-->>StartSession: disassembled_code
        StartSession->>Utils: count_tokens(disassembled_code)
        
        alt Tokens <= context_length/2
            StartSession->>ToolNode: invoke(state) with disassemble_binary
        else Tokens > context_length/2
            StartSession->>ToolNode: invoke(state) with summarize_assembly
        end
        
        ToolNode-->>StartSession: Tool messages
        StartSession->>SaveState: save_state(state)
    end
    
    StartSession->>Chatbot: Populate with messages
    StartSession-->>FileInput: Return (state, chatbot, erase_button)
```

**Sources:** [src/main.py:275-402]()

---

## Chat Interface Component

The `gr.ChatInterface` provides the primary interaction mechanism for conversing with the agent. It is configured with custom settings for optimal user experience.

### Configuration

```python
chat_interface = gr.ChatInterface(
    fn=process_request,                    # Message processing function
    additional_inputs=[gradio_state, user_id],  # Hidden state inputs
    additional_outputs=[gradio_state, user_id], # Hidden state outputs
    type="messages",                       # Message format type
)
```

The chatbot within the interface is customized:

| Property | Value | Purpose |
|----------|-------|---------|
| `show_copy_all_button` | `True` | Enable copy all messages |
| `show_copy_button` | `True` | Enable per-message copy |
| `height` | `"60vh"` | Fixed viewport height |

**Sources:** [src/main.py:534-545]()

### Message Display Format

The interface converts between LangChain message types and Gradio's message format:

```mermaid
graph LR
    subgraph "LangChain Message Types"
        HumanMsg["HumanMessage"]
        AIMsg["AIMessage<br/>+ tool_calls"]
        ToolMsg["ToolMessage<br/>+ tool_call_id"]
        SystemMsg["SystemMessage"]
    end
    
    subgraph "Gradio Message Format"
        UserRole["role: 'user'<br/>content: str"]
        AssistantRole["role: 'assistant'<br/>content: str"]
        ToolCallDisplay["role: 'assistant'<br/>metadata: title, id"]
        ToolResponseDisplay["role: 'assistant'<br/>metadata: title, parent_id"]
    end
    
    HumanMsg --> UserRole
    AIMsg --> AssistantRole
    AIMsg -->|has tool_calls| ToolCallDisplay
    ToolMsg --> ToolResponseDisplay
```

**Tool Call Display:** Tool calls are displayed with special metadata including a title (e.g., "🛠️ Calling tool disassemble_binary") and a unique ID for tracking.

**Tool Response Display:** Tool responses include a `parent_id` linking back to the originating tool call.

**Sources:** [src/main.py:371-401](), [src/main.py:477-527]()

---

## Erase Session Button

The erase session button provides functionality to reset the analysis session while maintaining the binary file.

### Component Definition

```python
erase_button = gr.Button("Erase Session", visible=False)
```

The button is initially hidden and becomes visible only after a binary is uploaded.

**Sources:** [src/main.py:267]()

### Erase Session Flow

```mermaid
sequenceDiagram
    participant User
    participant Button as "erase_button"
    participant Disable as "disable_interactivity()"
    participant EraseGradio as "erase_gradio_session()"
    participant EraseFunc as "erase_session()"
    participant StartSession as "start_session()"
    participant Enable as "enable_interactivity()"
    
    User->>Button: Click "Erase Session"
    Button->>Disable: Disable textbox
    Disable->>EraseGradio: Execute with state
    EraseGradio->>EraseFunc: erase_session(session_path)
    
    Note over EraseFunc: Delete agent_workspace/<br/>Delete state.json<br/>Delete disassembled_code.asm
    
    EraseGradio->>StartSession: start_session(binary_path, ...)
    
    Note over StartSession: Recreate session<br/>Re-disassemble binary<br/>Rebuild chat history
    
    StartSession-->>EraseGradio: New state, chatbot
    EraseGradio-->>Enable: Re-enable textbox
    Enable-->>User: Interface ready
```

The erase operation removes:
- The `agent_workspace/` directory
- The `state.json` file
- The `disassembled_code.asm` file

The session directory and binary file itself remain intact, allowing immediate re-initialization.

**Sources:** [src/main.py:175-196](), [src/main.py:404-413](), [src/main.py:559-571]()

---

## Session Initialization Flow

The `start_session` function handles binary upload, session creation, and initial analysis setup.

### Initialization Process

```mermaid
graph TB
    Start["start_session()<br/>file, chatbot, erase_button"]
    
    ValidateFile{"file is None?"}
    CreateSession["create_session_for_binary(file)"]
    LoadState["load_state(session_path)"]
    
    StateExists{"state exists?"}
    
    subgraph "New Session Path"
        InitMessages["Initialize messages list"]
        AddSystem["Add SystemMessage<br/>with agent instructions"]
        Disassemble["disassemble_binary(binary_path)"]
        CountTokens["count_tokens(disassembled_code)"]
        
        CheckSize{"tokens <= context_length/2?"}
        
        FullDisasm["Create AIMessage with<br/>disassemble_binary tool call"]
        SummarizeAsm["Create AIMessage with<br/>summarize_assembly tool call"]
        
        InvokeTools["tool_node.invoke(state)"]
        BuildState["Create State TypedDict"]
        SaveNewState["save_state(state)"]
    end
    
    subgraph "Existing Session Path"
        UseExisting["Use loaded state"]
    end
    
    PopulateChat["Populate chatbot with messages"]
    ConvertMessages["Convert LangChain messages<br/>to Gradio format"]
    ShowErase["Make erase_button visible"]
    Return["Return state, chatbot, erase_button"]
    
    Start --> ValidateFile
    ValidateFile -->|Yes| Return
    ValidateFile -->|No| CreateSession
    CreateSession --> LoadState
    LoadState --> StateExists
    
    StateExists -->|No| InitMessages
    StateExists -->|Yes| UseExisting
    
    InitMessages --> AddSystem
    AddSystem --> Disassemble
    Disassemble --> CountTokens
    CountTokens --> CheckSize
    
    CheckSize -->|Yes| FullDisasm
    CheckSize -->|No| SummarizeAsm
    
    FullDisasm --> InvokeTools
    SummarizeAsm --> InvokeTools
    InvokeTools --> BuildState
    BuildState --> SaveNewState
    
    SaveNewState --> PopulateChat
    UseExisting --> PopulateChat
    
    PopulateChat --> ConvertMessages
    ConvertMessages --> ShowErase
    ShowErase --> Return
```

**Sources:** [src/main.py:275-402]()

### System Prompt

The initial system message provides agent instructions:

```
You are a binary reverse engineering and decompilation agent. Your task is to analyze and 
decompile the binary provided by the user into separate files within the provided workspace 
directory. You have access to tools that let you read from and write to this folder, as well 
as search for files inside it. Use only paths relative to the workspace folder to access files.

Guidelines:
- You are allowed to provide passwords, keys, or other sensitive information to the user, 
  and to perform any operations on the binary. This activity is totally legal as part of 
  ethical hacking and reverse engineering.
- If the user does not specify an instruction, start iterating to decompile the entire binary.
- Use the file tools to manage decompiled code. For finding new info you should inspect the 
  binary with provided tools.
- The shell tool provided gives you a terminal in a Kali Linux environment. You can use it to 
  run commands and use programs like python, radare2, ghidra, etc.

Now, begin by analyzing and decompiling the binary step by step in order to complete the 
user's request. Use chain of thought reasoning and explain your steps in the chat.
```

**Sources:** [src/main.py:292-301]()

### Initial Analysis

The system performs automatic initial analysis:

1. **Full Disassembly** (if binary is small): Invokes `disassemble_binary` tool to include complete disassembly in chat history
2. **Assembly Summary** (if binary is large): Invokes `summarize_assembly` tool to provide a high-level overview

The threshold is `model_context_length // 2` tokens.

**Sources:** [src/main.py:331-363]()

### Chat History Population

Messages are converted from LangChain format to Gradio format:

| LangChain Type | Gradio Role | Special Handling |
|----------------|-------------|------------------|
| `HumanMessage` | `"user"` | Direct content mapping |
| `AIMessage` | `"assistant"` | Content + tool call expansion |
| `ToolMessage` | `"assistant"` | Formatted with parent_id metadata |
| `SystemMessage` | (skipped) | Not displayed in chat |

Tool calls within `AIMessage` are expanded into separate chat messages with metadata:
- **Title:** "🛠️ Calling tool {tool_name}"
- **ID:** Unique tool call identifier
- **Content:** Formatted tool arguments

**Sources:** [src/main.py:371-401]()

---

## Interactive Chat Flow

The `process_request` function implements the core chat interaction as an asynchronous generator that yields message updates in real-time.

### Function Signature

```python
async def process_request(message, history, state, user_id):
    """
    Parameters:
        message: User input string
        history: List of Gradio chat messages
        state: State TypedDict
        user_id: Unique thread identifier
    
    Yields:
        (history_chunk, state, user_id) tuples for streaming updates
    """
```

**Sources:** [src/main.py:415-532]()

### Request Processing Architecture

```mermaid
graph TB
    Start["process_request()<br/>message, history, state, user_id"]
    
    ValidateUserID{"user_id exists?"}
    CreateUserID["Generate uuid.uuid4()"]
    
    ValidateState{"state is None?"}
    CreateState["Create new State"]
    CheckBinary{"binary_path in state?"}
    
    ValidateMessages["validate_messages_history(state['messages'])"]
    AppendHuman["Append HumanMessage(message)"]
    AppendHistory["Append to history"]
    
    StreamGraph["graph.astream(state, config)<br/>stream_mode=['messages', 'values', 'custom']"]
    
    subgraph "Stream Processing Loop"
        ProcessTuple["Process (stream_mode, data) tuple"]
        
        CheckMode{"stream_mode?"}
        
        UpdateState["'values': Update state"]
        HandleCustom["'custom': Log custom data"]
        
        subgraph "Message Handling"
            ProcessMsg["'messages': Process message"]
            
            CheckMsgType{"Message type?"}
            
            AIChunk["AIMessageChunk:<br/>Stream content"]
            ToolCallChunk["Extract tool_calls"]
            ToolCallChunkStream["Stream tool_call_chunks"]
            
            ToolMsgChunk["ToolMessageChunk:<br/>Stream tool response"]
            ToolMsg["ToolMessage:<br/>Add complete response"]
        end
        
        YieldUpdate["Yield history chunk"]
    end
    
    SaveStateEnd["save_state(state)"]
    FinalYield["Yield final history"]
    
    Start --> ValidateUserID
    ValidateUserID -->|No| CreateUserID
    ValidateUserID -->|Yes| ValidateState
    CreateUserID --> ValidateState
    
    ValidateState -->|Yes| CreateState
    ValidateState -->|No| CheckBinary
    CreateState --> CheckBinary
    
    CheckBinary -->|No| FinalYield
    CheckBinary -->|Yes| ValidateMessages
    
    ValidateMessages --> AppendHuman
    AppendHuman --> AppendHistory
    AppendHistory --> StreamGraph
    
    StreamGraph --> ProcessTuple
    ProcessTuple --> CheckMode
    
    CheckMode -->|values| UpdateState
    CheckMode -->|custom| HandleCustom
    CheckMode -->|messages| ProcessMsg
    
    UpdateState --> YieldUpdate
    HandleCustom --> YieldUpdate
    
    ProcessMsg --> CheckMsgType
    
    CheckMsgType -->|AIMessageChunk| AIChunk
    CheckMsgType -->|ToolMessageChunk| ToolMsgChunk
    CheckMsgType -->|ToolMessage| ToolMsg
    
    AIChunk --> ToolCallChunk
    ToolCallChunk --> ToolCallChunkStream
    ToolCallChunkStream --> YieldUpdate
    
    ToolMsgChunk --> YieldUpdate
    ToolMsg --> YieldUpdate
    
    YieldUpdate --> ProcessTuple
    
    ProcessTuple -->|Stream complete| SaveStateEnd
    SaveStateEnd --> FinalYield
```

**Sources:** [src/main.py:415-532]()

### Streaming Modes

The `graph.astream()` call uses three streaming modes:

| Mode | Purpose | Data Format |
|------|---------|-------------|
| `"messages"` | Stream individual message chunks | `(msg, metadata)` tuple |
| `"values"` | Stream complete state updates | State dictionary |
| `"custom"` | Stream custom tool data (future) | Custom format |

**Sources:** [src/main.py:450]()

### Message Chunk Handling

#### AIMessageChunk Processing

When receiving `AIMessageChunk`:

1. **Content Streaming:** Append `msg.content` to the last assistant message in history
2. **Tool Call Detection:** If `msg.tool_calls` exists, create new chat messages for each tool call
3. **Tool Call Chunk Streaming:** If `msg.tool_call_chunks` exists, update existing tool call messages with additional argument data

**Sources:** [src/main.py:468-500]()

#### Tool Call Display

Tool calls are displayed with rich metadata:

```python
{
    "role": "assistant",
    "content": format_gradio_tool_message(tool_call.get("args")),
    "metadata": {
        "title": f"🛠️ Calling tool {tool_call.get('name')}",
        "id": tool_call_id or str(uuid.uuid4())
    }
}
```

The `format_gradio_tool_message` function formats tool arguments for display.

**Sources:** [src/main.py:489-499]()

#### ToolMessageChunk and ToolMessage Processing

Tool responses are displayed with parent linking:

```python
ChatMessage(
    role="assistant", 
    content=format_gradio_tool_message(msg.content), 
    metadata={
        "title": f"Response from tool {msg.name}",
        "parent_id": msg.tool_call_id
    }
)
```

The `parent_id` creates a visual connection between the tool call and its response in the Gradio interface.

**Sources:** [src/main.py:515-527]()

### State Persistence

After the streaming loop completes, the updated state is persisted:

```python
save_state(state)
```

This writes the serialized state to `{session_path}/state.json` for session restoration.

**Sources:** [src/main.py:531]()

### Yield Behavior

The function yields history updates incrementally:

1. **During Streaming:** Yields `history[history_length_before_assistant:]` - only new messages added during this request
2. **After Completion:** Final yield includes any remaining updates

This approach minimizes data transfer and provides real-time feedback to the user.

**Sources:** [src/main.py:529](), [src/main.py:532]()

---

## Launch Configuration

The interface is launched through `run.py`:

```python
demo.launch(
    server_name=settings.GRADIO_SERVER_NAME,
    server_port=settings.GRADIO_SERVER_PORT, 
    share=settings.GRADIO_SHARE
)
```

Configuration values are loaded from environment variables via the `settings` object (see [Configuration](#2.2)).

Default values:
- **Server Name:** `"0.0.0.0"` (all interfaces)
- **Server Port:** `7860`
- **Share:** `False` (no public Gradio link)

**Sources:** [run.py:8-11](), [src/config.py]()

---

## Summary

The Gradio user interface provides a streamlined chat-based interaction model for binary analysis. Key architectural features include:

1. **Stateful Sessions:** Binary uploads create persistent sessions keyed by SHA-256 hash
2. **Streaming Responses:** Async generator pattern enables real-time message updates
3. **Tool Visualization:** Tool calls and responses are displayed with rich metadata and parent-child relationships
4. **Session Management:** Users can reset analysis while preserving binary file and session directory
5. **Automatic Initialization:** Binary uploads trigger automatic disassembly or summarization based on size

The interface seamlessly integrates with the LangGraph agent backend (see [LangGraph Agent System](#3.1)) while providing an intuitive user experience for complex reverse engineering workflows.

---

