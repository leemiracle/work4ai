<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Agent · page 6 Server & Web UI · fetched 2026-11-18 -->

# Server & Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/memory/memory.py](qwen_agent/memory/memory.py)
- [qwen_agent/tools/storage.py](qwen_agent/tools/storage.py)
- [qwen_server/assistant_server.py](qwen_server/assistant_server.py)
- [qwen_server/database_server.py](qwen_server/database_server.py)
- [qwen_server/workstation_server.py](qwen_server/workstation_server.py)

</details>



## Purpose and Scope

This document describes the BrowserQwen server infrastructure, which provides web-based interfaces for interacting with Qwen agents. The system consists of three cooperating servers that enable document-based question answering, content generation, and code interpretation through browser-based UIs.

For information about the agent implementations used by these servers, see [Agent System](#2). For details about the Memory component and RAG processing, see [Assistant & RAG System](#2.3).

## Architecture Overview

The BrowserQwen application employs a three-server architecture where each server serves a distinct purpose:

```mermaid
graph TB
    subgraph "Browser Environment"
        BrowserExt["Browser Extension<br/>(Chrome/Firefox)"]
        UserBrowser["User Browser"]
    end
    
    subgraph "Workstation Server<br/>qwen_server/workstation_server.py"
        WSGradio["Gradio App<br/>port: workstation_port"]
        WSEditor["Editor Tab<br/>ArticleAgent"]
        WSChat["Chat Tab<br/>Assistant/ReActChat"]
        WSPure["Pure Chat Tab<br/>get_chat_model"]
    end
    
    subgraph "Assistant Server<br/>qwen_server/assistant_server.py"
        ASGradio["Gradio App<br/>port: app_in_browser_port"]
        ASAssistant["Assistant Agent<br/>In-page QA"]
    end
    
    subgraph "Database Server<br/>qwen_server/database_server.py"
        DBFastAPI["FastAPI App<br/>port: fast_api_port"]
        DBEndpoint["/endpoint<br/>POST handler"]
        DBMemory["Memory Agent<br/>File Processing"]
    end
    
    subgraph "Shared Storage<br/>work_space_root/"
        MetaFile["meta_data.jsonl<br/>Browsing metadata"]
        HistoryDir["history/<br/>Chat histories"]
        PopupCache["popup_url.jsonl<br/>Current URL cache"]
    end
    
    BrowserExt -->|"POST /endpoint<br/>task: cache"| DBEndpoint
    UserBrowser -->|"Access UI"| WSGradio
    UserBrowser -->|"Access UI"| ASGradio
    
    WSGradio --> WSEditor
    WSGradio --> WSChat
    WSGradio --> WSPure
    
    WSChat -->|"Read checked files"| MetaFile
    WSEditor -->|"Read checked files"| MetaFile
    
    ASAssistant -->|"Read current page"| PopupCache
    ASAssistant -->|"Read/Write history"| HistoryDir
    
    DBEndpoint --> DBMemory
    DBMemory -->|"Process files<br/>Cache results"| MetaFile
    DBMemory -->|"Clear history"| HistoryDir
    
    WSGradio -.->|"CORS allowed"| DBFastAPI
```

**Sources:** [qwen_server/workstation_server.py:1-618](), [qwen_server/assistant_server.py:1-152](), [qwen_server/database_server.py:1-140]()

### Server Components

| Server | Technology | Port Configuration | Primary Purpose |
|--------|-----------|-------------------|-----------------|
| Workstation | Gradio | `server_config.server.workstation_port` | Main editing and chat interface with browsing history integration |
| Assistant | Gradio | `server_config.server.app_in_browser_port` | In-browser popup for page-specific Q&A |
| Database | FastAPI | `server_config.server.fast_api_port` | Background caching service for browser extension |

**Sources:** [qwen_server/workstation_server.py:37-39](), [qwen_server/assistant_server.py:35-38](), [qwen_server/database_server.py:39-41]()

## Configuration and Initialization

All three servers read from a shared configuration file `server_config.json` located in the `qwen_server/` directory. This configuration is parsed into a `GlobalConfig` object that defines:

- Server hostnames and ports (`server.server_host`, `server.workstation_port`, etc.)
- LLM configuration (`server.llm`, `server.api_key`, `server.model_server`)
- Path configurations (`path.work_space_root`, `path.download_root`, `path.code_interpreter_ws`)
- Operational parameters (`server.max_days`, `server.max_ref_token`)

**Sources:** [qwen_server/workstation_server.py:36-48](), [qwen_server/database_server.py:38-41](), [qwen_server/assistant_server.py:35-47]()

## Server Interaction Flow

The following diagram shows how data flows between servers and storage during typical operations:

```mermaid
sequenceDiagram
    participant BrowserExt as "Browser Extension"
    participant DB as "Database Server<br/>FastAPI"
    participant MemAgent as "Memory Agent<br/>mem.run()"
    participant Storage as "File System<br/>meta_data.jsonl<br/>history/"
    participant WS as "Workstation Server<br/>Gradio"
    participant AS as "Assistant Server<br/>Gradio"
    
    Note over BrowserExt,Storage: Page Caching Flow
    BrowserExt->>DB: POST /endpoint<br/>{task: 'cache', url, content}
    DB->>Storage: save_browsing_meta_data(url, '[CACHING]')
    DB->>Storage: save_history(None, url)<br/>Clear old history
    DB->>MemAgent: mem.run([{role: 'user', content: [{file: url}]}])
    MemAgent->>MemAgent: Parse document<br/>Index chunks<br/>Generate embeddings
    MemAgent-->>DB: Processing complete
    DB->>Storage: save_browsing_meta_data(url, title)
    
    Note over WS,Storage: Workstation Query Flow
    WS->>Storage: read_meta_data_by_condition(checked=True)
    Storage-->>WS: List of checked URLs
    WS->>WS: Assistant.run(messages + checked files)
    WS->>Storage: Update app_global_para['messages']
    
    Note over AS,Storage: In-Browser Assistant Flow
    AS->>Storage: Read popup_url.jsonl
    Storage-->>AS: Current page URL
    AS->>AS: Assistant.run([{file: page_url}])
    AS->>Storage: save_history(history, page_url)
```

**Sources:** [qwen_server/database_server.py:91-113](), [qwen_server/workstation_server.py:284-309](), [qwen_server/assistant_server.py:87-107]()

## Workstation Server Components

The Workstation Server ([qwen_server/workstation_server.py]()) provides the main user interface with three distinct tabs:

### Tab Structure

```mermaid
graph LR
    subgraph "Gradio Demo (workstation_server.py)"
        BrowserList["Browsing History Panel<br/>update_browser_list()"]
        
        subgraph "Editor Tab (default-tab)"
            EditArea["edit_area<br/>Textbox (30 lines)"]
            ContinueBtn["Continue Button<br/>generate()"]
            CmdArea["cmd_area<br/>Inner Thought Display"]
            MarkdownOut["Markdown/HTML/Raw Output"]
        end
        
        subgraph "Chat Tab (chat-tab)"
            ChatBot["mgr.Chatbot<br/>height=680"]
            FileUpload["file_btn<br/>UploadButton"]
            PluginDropdown["plug_bt<br/>[CI_OPTION, DOC_OPTION]"]
            ChatInput["chat_txt<br/>Textbox"]
        end
        
        subgraph "Pure Chat Tab (pure-chat-tab)"
            PureChatBot["pure_chatbot<br/>mgr.Chatbot"]
            PureChatInput["chat_txt<br/>Textbox"]
        end
    end
    
    BrowserList -.->|"Read checked files"| EditArea
    BrowserList -.->|"Read checked files"| ChatBot
    
    EditArea --> ContinueBtn
    ContinueBtn -->|"Route by flags"| CmdArea
    CmdArea -->|"format_generate()"| MarkdownOut
    
    ChatInput --> ChatBot
    FileUpload -->|"add_file()"| ChatBot
    PluginDropdown -->|"CI_OPTION vs DOC_OPTION"| ChatBot
```

**Sources:** [qwen_server/workstation_server.py:405-617]()

### Agent Routing in Editor Tab

The Editor tab uses special command flags to route requests to different agents:

| Flag | Pattern | Agent Used | Purpose |
|------|---------|-----------|---------|
| `/code` | `/code + query` | `ReActChat(function_list=['code_interpreter'])` | Execute Python code in sandbox |
| `/plug` | `/plug + query` | `ReActChat(function_list=['code_interpreter', 'image_gen'])` | Use multiple plugins |
| `/title` | `/title + content` | `ArticleAgent(full_article=True)` | Generate complete article with planning |
| (none) | Regular text | `ArticleAgent(full_article=False)` | Continue writing based on context |

**Sources:** [qwen_server/workstation_server.py:323-384](), [qwen_server/workstation_server.py:61-63]()

### Chat Tab Operation Modes

The Chat tab supports two operation modes controlled by the `plug_bt` dropdown ([qwen_server/workstation_server.py:543-548]()):

**Document QA Mode** (`DOC_OPTION`):
- Uses `Assistant` agent with RAG capabilities
- Automatically includes all checked files from browsing history
- Implementation: [qwen_server/workstation_server.py:284-309]()

**Code Interpreter Mode** (`CI_OPTION`):
- Uses `ReActChat` agent with `code_interpreter` tool
- Supports file upload for data analysis
- Only sends uploaded file on first upload (`is_first_upload` flag)
- Implementation: [qwen_server/workstation_server.py:245-282]()

**Sources:** [qwen_server/workstation_server.py:189-196](), [qwen_server/workstation_server.py:245-309]()

## Database Server Architecture

The Database Server provides a REST API for the browser extension and manages file caching through the Memory component:

```mermaid
graph TB
    subgraph "FastAPI Application (database_server.py)"
        Endpoint["/endpoint POST handler<br/>web_listening()"]
        
        subgraph "Task Handlers"
            ChangeCheckbox["change_checkbox_state()<br/>Toggle file selection"]
            CachePage["cache_page()<br/>Process & cache file"]
            UpdatePopURL["update_pop_url()<br/>Set current page"]
        end
        
        CORSMiddleware["CORS Middleware<br/>allow_origins: workstation_port"]
        StaticFiles["StaticFiles Mount<br/>/static → code_interpreter_ws"]
    end
    
    subgraph "Storage Layer"
        MetaJSON["meta_data.jsonl<br/>Per-URL metadata<br/>{url, title, checked}"]
        HistoryJSON["history/<url_hash>.json<br/>Chat history per page"]
        PopupJSON["popup_url.jsonl<br/>Current browser URL"]
    end
    
    subgraph "Processing"
        MemoryAgent["Memory Agent<br/>mem = Memory()"]
        Multiprocessing["multiprocessing.Process<br/>Async caching"]
    end
    
    Endpoint -->|"task: 'change_checkbox'"| ChangeCheckbox
    Endpoint -->|"task: 'cache'"| CachePage
    Endpoint -->|"task: 'pop_url'"| UpdatePopURL
    
    ChangeCheckbox --> MetaJSON
    UpdatePopURL --> PopupJSON
    
    CachePage --> Multiprocessing
    Multiprocessing --> MemoryAgent
    MemoryAgent -->|"Parse & index"| MetaJSON
    MemoryAgent -->|"Clear old history"| HistoryJSON
    
    CORSMiddleware -.->|"Allow requests from"| Endpoint
```

**Sources:** [qwen_server/database_server.py:46-140]()

### Endpoint Task Types

The `/endpoint` POST handler ([qwen_server/database_server.py:115-133]()) processes three task types:

1. **`change_checkbox`**: Toggles the `checked` state for a URL in `meta_data.jsonl`
   - Handler: `change_checkbox_state(key)` [qwen_server/database_server.py:82-88]()
   - Used when user checks/unchecks files in browsing history

2. **`cache`**: Processes and caches a webpage or document
   - Handler: `cache_page(**kwargs)` spawned in separate process [qwen_server/database_server.py:91-113]()
   - Saves page content if provided, runs Memory agent to parse and index
   - Updates metadata from `[CACHING]` to actual title after processing

3. **`pop_url`**: Updates the current browser page URL
   - Handler: `update_pop_url(url)` [qwen_server/database_server.py:71-79]()
   - Writes to `popup_url.jsonl` for Assistant Server to read

**Sources:** [qwen_server/database_server.py:71-133]()

### CORS Configuration

The Database Server configures CORS to allow requests from the Workstation Server:

```python
origins = [
    'http://127.0.0.1:' + str(server_config.server.workstation_port),
    'http://localhost:' + str(server_config.server.workstation_port),
    'http://0.0.0.0:' + str(server_config.server.workstation_port),
    'http://' + get_local_ip() + ':' + str(server_config.server.workstation_port),
]
```

This enables cross-origin communication for operations like updating the browsing history display.

**Sources:** [qwen_server/database_server.py:48-62]()

## Assistant Server (In-Browser)

The Assistant Server ([qwen_server/assistant_server.py]()) provides a lightweight chat interface designed to be embedded in browser popups:

```mermaid
graph TB
    subgraph "Gradio Interface (assistant_server.py)"
        ChatbotUI["gr.Chatbot<br/>height=480<br/>Avatar: Qwen"]
        TextInput["txt: Textbox<br/>'Chat with Qwen...'"]
        Buttons["Buttons: Clear, Stop, Retry"]
    end
    
    subgraph "Core Functions"
        AddText["add_text(history, text)<br/>Append user message"]
        BotFunc["bot(history)<br/>Main response logic"]
        SetURL["set_url()<br/>Read popup_url.jsonl"]
        InitChatbot["init_chatbot()<br/>Load saved history"]
        ClearSession["clear_session()<br/>Clear history"]
    end
    
    subgraph "Storage Access"
        PopupCache["popup_url.jsonl<br/>Current page URL"]
        MetaData["meta_data.jsonl<br/>Check if page cached"]
        HistoryFiles["history/<url_hash>.json<br/>Per-page chat history"]
    end
    
    subgraph "Agent"
        AssistantAgent["Assistant(llm=llm_config)<br/>Global instance"]
    end
    
    TextInput -->|"submit"| AddText
    AddText --> BotFunc
    BotFunc --> SetURL
    SetURL --> PopupCache
    BotFunc --> AssistantAgent
    AssistantAgent -->|"messages=[{text, file: page_url}]"| BotFunc
    BotFunc --> HistoryFiles
    
    ChatbotUI -->|"demo.load"| InitChatbot
    InitChatbot --> PopupCache
    InitChatbot --> MetaData
    InitChatbot --> HistoryFiles
    
    Buttons --> ClearSession
    ClearSession --> HistoryFiles
```

**Sources:** [qwen_server/assistant_server.py:1-152]()

### Session Initialization Flow

When the Assistant popup opens, it executes the following initialization sequence:

1. **Load Current URL**: `set_url()` reads the last entry from `popup_url.jsonl` ([qwen_server/assistant_server.py:75-84]())
2. **Check Cache Status**: `read_meta_data_by_condition()` verifies the page is processed ([qwen_server/assistant_server.py:112]())
3. **Load Chat History**: `read_history()` retrieves previous conversation for this URL ([qwen_server/assistant_server.py:119]())

Status messages displayed:
- Not cached: "Please add this page to Qwen's Reading List first!"
- Caching in progress: "Please reopen later, Qwen is analyzing this page..."
- Ready: Load and display chat history

**Sources:** [qwen_server/assistant_server.py:109-120]()

### Response Generation

The `bot()` function handles message generation ([qwen_server/assistant_server.py:87-107]()):

```python
def bot(history):
    page_url = set_url()  # Get current page URL
    messages = [{'role': 'user', 'content': [{'text': history[-1][0]}, {'file': page_url}]}]
    response = assistant.run(messages=messages, max_ref_token=server_config.server.max_ref_token)
    # Stream response updates to history
    for rsp in response:
        if rsp:
            history[-1][1] = rsp[-1]['content']
            yield history
    save_history(history, page_url, history_dir)  # Persist conversation
```

Each query automatically includes the current page as a file attachment, enabling the Assistant to answer questions about the page content using RAG.

**Sources:** [qwen_server/assistant_server.py:87-107]()

## Storage and Metadata Management

The three servers share several JSON/JSONL files for coordination:

### File Structure

| File | Format | Purpose | Primary Writers | Primary Readers |
|------|--------|---------|----------------|-----------------|
| `meta_data.jsonl` | JSONL | URL metadata with `{url, title, checked, time}` | Database Server | All servers |
| `history/<url_hash>.json` | JSON | Chat history per URL | Assistant/Database Servers | Assistant Server |
| `popup_url.jsonl` | JSONL | Current browser tab URL | Database Server | Assistant Server |

**Sources:** [qwen_server/workstation_server.py:70](), [qwen_server/database_server.py:66-68](), [qwen_server/assistant_server.py:55-57]()

### Metadata Schema

The `meta_data.jsonl` file stores one JSON object per line with the following structure:

```json
{
  "url": "file:///path/to/document.pdf",
  "title": "document.pdf",
  "checked": true,
  "time": "2024-01-15"
}
```

The `checked` field determines whether the file is included in Workstation queries. Users toggle this through the browsing history checkbox UI, which triggers the `change_checkbox` endpoint.

**Sources:** [qwen_server/database_server.py:82-88](), [qwen_server/workstation_server.py:154-170]()

## Global State Management

### Workstation Server State

The Workstation Server maintains application state in `app_global_para` dictionary ([qwen_server/workstation_server.py:49-57]()):

```python
app_global_para = {
    'time': [str(datetime.date.today()), str(datetime.date.today())],  # Date range filter
    'messages': [],  # Chat tab conversation history
    'last_turn_msg_id': [],  # Indices for retry/undo
    'is_first_upload': True,  # Code interpreter file upload state
    'uploaded_ci_file': '',  # Path to uploaded file for CI
    'pure_messages': [],  # Pure chat tab conversation
    'pure_last_turn_msg_id': [],  # Pure chat retry indices
}
```

This global state enables:
- Date-based filtering of browsing history
- Conversation history tracking across tabs
- Retry/undo functionality via message index tracking
- File upload state management for code interpreter

**Sources:** [qwen_server/workstation_server.py:49-57](), [qwen_server/workstation_server.py:95-114]()

## Memory Agent Integration

Both Database and Workstation servers instantiate the Memory agent for file processing:

**Database Server** ([qwen_server/database_server.py:44]()):
```python
mem = Memory()  # Used for caching browser pages
```

**Workstation Server** ([qwen_server/workstation_server.py:131]()):
```python
mem = Memory()  # Used for ad-hoc file uploads in Chat tab
```

The Memory agent processes files by:
1. Parsing documents using `doc_parser` tool
2. Chunking content based on `parser_page_size`
3. Indexing chunks for retrieval
4. Returning processed content for RAG queries

See [Assistant & RAG System](#2.3) for detailed Memory component behavior.

**Sources:** [qwen_server/database_server.py:44](), [qwen_server/workstation_server.py:131](), [qwen_agent/memory/memory.py:32-155]()

---

