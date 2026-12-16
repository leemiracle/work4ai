<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 5 AI Agent System · fetched 2026-12-14 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)

</details>



The AI Agent System is the core intelligence layer of OpenRoom, powering the conversational AI that interacts with users through the ChatPanel. This system orchestrates multi-turn conversations with Large Language Models (LLMs), executes tool calls to interact with the desktop environment, and maintains context across sessions. The agent can perform complex workflows by chaining multiple tool calls, such as reading files, analyzing content, modifying data, and then responding to the user with appropriate character emotions.

For information about specific tool implementations, see [Tool Execution System](#5.2). For LLM provider configuration and API integration details, see [LLM Integration](#5.1). For image generation capabilities, see [Image Generation](#5.3). For memory management, see [Memory and Context Management](#5.4).

---

## System Overview

The AI Agent operates as a stateful conversation orchestrator that bridges user intent with system capabilities. It receives user messages, constructs context-aware prompts, invokes LLM APIs, interprets tool call responses, executes those tools, and delivers character-appropriate responses.

### Agent Architecture Diagram

```mermaid
graph TB
    User["User Input"] --> ChatPanel["ChatPanel Component"]
    ChatPanel --> runConversation["runConversation()"]
    
    runConversation --> BuildPrompt["buildSystemPrompt()"]
    BuildPrompt --> CharContext["Character Context<br/>(getCharacterPromptContext)"]
    BuildPrompt --> ModContext["Mod Stage Context<br/>(ModManager.buildStageReminder)"]
    BuildPrompt --> MemContext["Memory Context<br/>(buildMemoryPrompt)"]
    
    runConversation --> LLMCall["chat()"]
    LLMCall --> Provider{LLM Provider}
    Provider -->|openai/deepseek| chatOpenAI["chatOpenAI()"]
    Provider -->|anthropic/minimax| chatAnthropic["chatAnthropic()"]
    
    chatOpenAI --> Proxy["/api/llm-proxy"]
    chatAnthropic --> Proxy
    Proxy --> ExternalLLM["External LLM API"]
    
    ExternalLLM --> Response["LLM Response"]
    Response --> ToolCheck{Has<br/>tool_calls?}
    
    ToolCheck -->|No| DisplayMsg["Display Message"]
    ToolCheck -->|Yes| ToolDispatch["Tool Dispatcher"]
    
    ToolDispatch --> RespondTool["respond_to_user"]
    ToolDispatch --> FinishTarget["finish_target"]
    ToolDispatch --> FileTools["File Tools"]
    ToolDispatch --> AppTools["App Tools"]
    ToolDispatch --> MemoryTools["Memory Tools"]
    ToolDispatch --> ImageTools["Image Gen Tools"]
    
    RespondTool --> UpdateUI["Update UI<br/>(emotion, replies)"]
    FinishTarget --> UpdateMod["Update Mod State"]
    FileTools --> FileOps["executeFileTool()"]
    AppTools --> AppActions["dispatchAgentAction()"]
    MemoryTools --> MemOps["executeMemoryTool()"]
    ImageTools --> ImageGen["executeImageGenTool()"]
    
    UpdateUI --> Complete["Conversation Complete"]
    UpdateMod --> LoopBack["Add tool results<br/>to context"]
    FileOps --> LoopBack
    AppActions --> LoopBack
    MemOps --> LoopBack
    ImageGen --> LoopBack
    
    LoopBack --> IterCheck{iterations < 10?}
    IterCheck -->|Yes| LLMCall
    IterCheck -->|No| Complete
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906](), [apps/webuiapps/src/lib/llmClient.ts:152-352]()

---

## Conversation Loop (runConversation)

The `runConversation` function implements a sophisticated multi-turn conversation loop that allows the agent to execute multiple tool calls before responding to the user. This enables complex workflows where the agent can gather information, make decisions, and take actions across multiple iterations.

### Conversation Flow

```mermaid
stateDiagram-v2
    [*] --> Initialize: handleSend() called
    
    Initialize --> SeedMeta: seedMetaFiles()<br/>loadActionsFromMeta()
    SeedMeta --> BuildContext: Build system prompt<br/>+ chat history
    
    BuildContext --> CallLLM: chat(messages, tools, config)
    
    CallLLM --> ParseResponse: Parse LLM response
    ParseResponse --> CheckTools: Check tool_calls[]
    
    CheckTools --> NoTools: tool_calls.length === 0
    CheckTools --> HasTools: tool_calls.length > 0
    
    NoTools --> DisplayFallback: Display plain text<br/>(fallback)
    DisplayFallback --> [*]
    
    HasTools --> ExecuteTools: For each tool_call
    
    ExecuteTools --> RespondToUser: respond_to_user
    ExecuteTools --> FinishTargetTool: finish_target
    ExecuteTools --> ListApps: list_apps
    ExecuteTools --> AppAction: app_action
    ExecuteTools --> FileTool: file_read/write/list/delete
    ExecuteTools --> MemoryTool: save_memory
    ExecuteTools --> ImageTool: generate_image
    
    RespondToUser --> FinalResponse: Display character message<br/>Update emotion<br/>Set suggested replies
    FinalResponse --> [*]
    
    FinishTargetTool --> UpdateModState: ModManager.finishTarget()<br/>Save mod collection
    ListApps --> ToolResult: executeListApps()
    AppAction --> ToolResult: dispatchAgentAction()
    FileTool --> ToolResult: executeFileTool()
    MemoryTool --> ToolResult: executeMemoryTool()
    ImageTool --> ToolResult: executeImageGenTool()
    
    UpdateModState --> AddToolMsg: Add tool result to context
    ToolResult --> AddToolMsg
    
    AddToolMsg --> CheckIterations: iterations++
    CheckIterations --> MaxReached: iterations >= 10
    CheckIterations --> Continue: iterations < 10
    
    MaxReached --> [*]
    Continue --> CallLLM: Loop with updated context
    
    note right of CallLLM
        Each iteration includes:
        - System prompt
        - Full chat history
        - All previous tool results
    end note
    
    note right of RespondToUser
        respond_to_user is MANDATORY
        Agent must use this to end turn
    end note
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:623-906]()

### Key Implementation Details

| Aspect | Implementation | Location |
|--------|---------------|----------|
| **Maximum Iterations** | 10 iterations per user message | [index.tsx:648]() |
| **Tool Result Accumulation** | `pendingToolCallsRef.current` tracks calls for display | [index.tsx:649, 705-706]() |
| **Context Building** | System prompt + chat history + tool results | [index.tsx:641-644]() |
| **Termination Condition** | `respond_to_user` tool call or max iterations | [index.tsx:689-719]() |
| **Tool Result Format** | `{ role: 'tool', content: result, tool_call_id: id }` | [index.tsx:717-718]() |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:623-906]()

---

## System Prompt Construction

The system prompt is dynamically constructed for each conversation turn, incorporating character personality, story progression state, tool instructions, and conversational memories. This context-aware prompt ensures the agent behaves consistently with the character's persona and current narrative stage.

### buildSystemPrompt Function

```mermaid
graph TB
    BuildPrompt["buildSystemPrompt(character, modManager, hasImageGen, memories)"]
    
    BuildPrompt --> CharPrompt["getCharacterPromptContext(character)"]
    CharPrompt --> CharDetails["Character personality<br/>background<br/>speaking style"]
    
    BuildPrompt --> ModPrompt["modManager.buildStageReminder()"]
    ModPrompt --> ModDetails["Current stage name<br/>Stage description<br/>Pending targets"]
    
    BuildPrompt --> ToolInstructions["Tool Usage Instructions"]
    ToolInstructions --> AppWorkflow["App interaction workflow<br/>6-step process"]
    ToolInstructions --> Rules["Strict rules<br/>data mutation patterns"]
    ToolInstructions --> UserActions["User action handling"]
    
    BuildPrompt --> ImageCheck{hasImageGen?}
    ImageCheck -->|Yes| ImagePrompt["Add generate_image<br/>capability description"]
    ImageCheck -->|No| Skip["Skip image gen"]
    
    BuildPrompt --> MemPrompt["buildMemoryPrompt(memories)"]
    MemPrompt --> MemDetails["Saved memories<br/>from previous sessions"]
    
    CharDetails --> Concat["Concatenate all sections"]
    ModDetails --> Concat
    AppWorkflow --> Concat
    Rules --> Concat
    UserActions --> Concat
    ImagePrompt --> Concat
    Skip --> Concat
    MemDetails --> Concat
    
    Concat --> FinalPrompt["Final System Prompt"]
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]()

### System Prompt Components

The system prompt consists of several critical sections:

**1. Character Context** ([index.tsx:177]())
- Personality traits and background from `CharacterConfig`
- Speaking style and behavioral patterns
- Retrieved via `getCharacterPromptContext(character)`

**2. Mod Stage Context** ([index.tsx:179-181]())
- Current stage name and description
- Pending targets (objectives) that need completion
- Generated by `modManager.buildStageReminder()`
- Only included if a mod is active

**3. Tool Usage Instructions** ([index.tsx:183-203]())

The prompt includes a 6-step workflow for app interactions:
1. `list_apps` — discover available apps
2. `file_read("apps/{appName}/meta.yaml")` — learn app's actions
3. `file_read("apps/{appName}/guide.md")` — learn data schema
4. `file_list/file_read` — explore existing data
5. `file_write/file_delete` — create/modify data
6. `app_action` — notify app to reload

**Critical Rules:**
- Always operate on the user-specified app (no redirection)
- Data mutations MUST use `file_write/file_delete` (not `app_action`)
- After `file_write`, ALWAYS call `app_action` with REFRESH action
- NAS paths like `/articles/xxx.json` map to `apps/{appName}/data/articles/xxx.json`

**4. Mandatory Response Requirement** ([index.tsx:203]())
```
IMPORTANT: You MUST use the respond_to_user tool to send all messages to the user. 
Do NOT output plain text responses. Include your emotion and 3 suggested replies.
```

**5. Image Generation** ([index.tsx:203]())
- Conditionally included if `imageGenConfig.apiKey` is present
- Informs agent of `generate_image` tool availability

**6. Memory Context** ([index.tsx:205]())
- Previously saved memories via `buildMemoryPrompt(memories)`
- Provides conversation continuity across sessions

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208](), [apps/webuiapps/src/lib/characterManager.ts](), [apps/webuiapps/src/lib/modManager.ts](), [apps/webuiapps/src/lib/memoryManager.ts]()

---

## Tool Categories and Execution

The agent has access to seven categories of tools, each serving specific purposes within the system. Tools are defined as JSON schemas following the OpenAI/Anthropic function calling format and are executed via dedicated handlers.

### Tool Definition and Execution Mapping

```mermaid
graph LR
    subgraph "Tool Definitions"
        RespondDef["getRespondToUserToolDef()"]
        FinishDef["getFinishTargetToolDef()"]
        ListAppsDef["getListAppsToolDefinition()"]
        AppActionDef["getAppActionToolDefinition()"]
        FileDefs["getFileToolDefinitions()"]
        MemDefs["getMemoryToolDefinitions()"]
        ImageDefs["getImageGenToolDefinitions()"]
    end
    
    subgraph "Tool Execution"
        RespondExec["Direct execution<br/>addMessage() + setSuggestedReplies()"]
        FinishExec["modManager.finishTarget()"]
        ListExec["executeListApps()"]
        AppExec["resolveAppAction() + dispatchAgentAction()"]
        FileExec["executeFileTool()"]
        MemExec["executeMemoryTool()"]
        ImageExec["executeImageGenTool()"]
    end
    
    subgraph "Side Effects"
        UIUpdate["UI State Updates<br/>messages, emotion, replies"]
        ModUpdate["Mod State Persistence<br/>saveModCollection()"]
        FileSystem["File System Operations<br/>/api/session-data"]
        AppWindow["App Window Control<br/>postMessage"]
        MemStore["Memory Storage<br/>sessions/memories/"]
        ImageDisplay["Image Display<br/>Data URL in message"]
    end
    
    RespondDef --> RespondExec
    RespondExec --> UIUpdate
    
    FinishDef --> FinishExec
    FinishExec --> ModUpdate
    
    ListAppsDef --> ListExec
    ListExec --> UIUpdate
    
    AppActionDef --> AppExec
    AppExec --> AppWindow
    
    FileDefs --> FileExec
    FileExec --> FileSystem
    
    MemDefs --> MemExec
    MemExec --> MemStore
    
    ImageDefs --> ImageExec
    ImageExec --> ImageDisplay
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-165, 630-638, 680-901]()

### Tool Catalog

| Tool Name | Purpose | Parameters | Executor | Lines |
|-----------|---------|------------|----------|-------|
| **respond_to_user** | Send message to user with character emotion and suggested replies (MANDATORY) | `character_expression.content`, `character_expression.emotion`, `user_interaction.suggested_replies` | Inline in runConversation | [689-719]() |
| **finish_target** | Mark story targets as completed | `target_ids: number[]` | `modManager.finishTarget()` | [723-749]() |
| **list_apps** | Discover available VibeApps | None | `executeListApps()` | [753-760]() |
| **app_action** | Control app windows and notify apps of agent actions | `app_name`, `action_type`, `params` (JSON string) | `resolveAppAction()` + `dispatchAgentAction()` | [851-893]() |
| **file_read** | Read file content | `path` | `executeFileTool()` | [764-787]() |
| **file_write** | Write file content | `path`, `content` | `executeFileTool()` | [764-787]() |
| **file_list** | List directory contents | `path` | `executeFileTool()` | [764-787]() |
| **file_delete** | Delete file | `path` | `executeFileTool()` | [764-787]() |
| **save_memory** | Save conversational memory | `content` | `executeMemoryTool()` | [824-847]() |
| **generate_image** | Generate image from text prompt | `prompt` | `executeImageGenTool()` | [791-820]() |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-165, 630-638, 680-901]()

### Critical Tool: respond_to_user

The `respond_to_user` tool is **mandatory** for the agent to communicate with users. The agent is explicitly instructed to never output plain text responses directly.

**Tool Definition Structure** ([index.tsx:103-143]()):
```typescript
{
  name: 'respond_to_user',
  description: 'Send a message to the user as the character. ALWAYS use this tool to respond — never output plain text.',
  parameters: {
    character_expression: {
      content: string,  // Message text (dialogue with optional action descriptions in parentheses)
      emotion?: string  // happy, shy, peaceful, depressing, angry
    },
    user_interaction: {
      suggested_replies?: string[]  // List of 3 suggested replies (under 25 chars each)
    }
  }
}
```

**Execution Flow** ([index.tsx:689-719]()):
1. Extract `character_expression.content` and `emotion`
2. Extract `suggested_replies` array
3. Call `addMessage()` to display in chat UI
4. Call `setSuggestedReplies()` to show quick reply buttons
5. If emotion provided, call `clearEmotionVideoCache()` and `setCurrentEmotion()`
6. Clear `pendingToolCallsRef` (display accumulated tool calls)
7. Update chat history
8. Return tool result "Message delivered."

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-143, 689-719]()

---

## LLM Provider Integration

The agent supports multiple LLM providers through a unified `chat()` interface that abstracts provider-specific message formats and API endpoints.

### Provider Configuration

```mermaid
graph TB
    Config["LLMConfig"]
    
    Config --> Provider{provider}
    Provider -->|openai| OpenAIDefaults["baseUrl: api.openai.com<br/>model: gpt-5.3-chat-latest"]
    Provider -->|deepseek| DeepSeekDefaults["baseUrl: api.deepseek.com<br/>model: deepseek-chat"]
    Provider -->|anthropic| AnthropicDefaults["baseUrl: api.anthropic.com<br/>model: claude-opus-4-6"]
    Provider -->|minimax| MinimaxDefaults["baseUrl: api.minimax.io/anthropic<br/>model: MiniMax-M2.5"]
    
    Config --> ApiKey["apiKey: string"]
    Config --> BaseURL["baseUrl: string"]
    Config --> Model["model: string"]
    Config --> CustomHeaders["customHeaders?: string<br/>(Key: Value, one per line)"]
    
    OpenAIDefaults --> Chat["chat()"]
    DeepSeekDefaults --> Chat
    AnthropicDefaults --> Chat
    MinimaxDefaults --> Chat
    
    ApiKey --> Chat
    BaseURL --> Chat
    Model --> Chat
    CustomHeaders --> Parse["parseCustomHeaders()"]
    Parse --> Prefixed["x-custom-* headers"]
    Prefixed --> Chat
    
    Chat --> Route{provider}
    Route -->|openai/deepseek| ChatOpenAI["chatOpenAI()"]
    Route -->|anthropic/minimax| ChatAnthropic["chatAnthropic()"]
    
    ChatOpenAI --> Proxy["/api/llm-proxy"]
    ChatAnthropic --> Proxy
    
    Proxy --> External["External LLM API"]
```

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:1-90, 152-170]()

### Supported Providers

| Provider | Default Base URL | Default Model | Message Format | API Version Header |
|----------|-----------------|---------------|----------------|-------------------|
| **openai** | `https://api.openai.com` | `gpt-5.3-chat-latest` | OpenAI Chat Completions | None |
| **deepseek** | `https://api.deepseek.com` | `deepseek-chat` | OpenAI Chat Completions | None |
| **anthropic** | `https://api.anthropic.com` | `claude-opus-4-6` | Anthropic Messages | `anthropic-version: 2023-06-01` |
| **minimax** | `https://api.minimax.io/anthropic` | `MiniMax-M2.5` | Anthropic Messages | `anthropic-version: 2023-06-01` |

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:73-86]()

### Message Format Translation

The system translates between the unified internal format and provider-specific formats.

**OpenAI Format** ([llmClient.ts:172-232]()):
- Direct pass-through of `ChatMessage[]` array
- Tool calls: `tool_calls` array with `id`, `type: 'function'`, `function.name`, `function.arguments`
- Tool results: `role: 'tool'`, `content`, `tool_call_id`
- Endpoint: `/v1/chat/completions`
- Auth: `Authorization: Bearer ${apiKey}`

**Anthropic Format** ([llmClient.ts:234-352]()):
- System message extracted to separate `system` field
- Tool calls converted to content blocks: `{ type: 'tool_use', id, name, input }`
- Tool results converted to: `{ role: 'user', content: [{ type: 'tool_result', tool_use_id, content }] }`
- Tools schema: `{ name, description, input_schema }` (not `function` wrapper)
- Endpoint: `/v1/messages`
- Auth: `x-api-key: ${apiKey}`
- Required: `max_tokens: 4096`

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:172-352]()

### LLM Proxy Architecture

All LLM requests are routed through `/api/llm-proxy` to keep API keys secure and enable custom header forwarding.

```mermaid
sequenceDiagram
    participant Agent as runConversation()
    participant ChatFn as chat()
    participant Proxy as /api/llm-proxy
    participant External as External LLM API
    
    Agent->>ChatFn: chat(messages, tools, config)
    
    alt OpenAI/DeepSeek
        ChatFn->>ChatFn: chatOpenAI()
        ChatFn->>Proxy: POST /api/llm-proxy<br/>Authorization: Bearer {apiKey}<br/>X-LLM-Target-URL: {baseUrl}/v1/chat/completions<br/>x-custom-*: {customHeaders}
    else Anthropic/MiniMax
        ChatFn->>ChatFn: chatAnthropic()
        ChatFn->>ChatFn: Transform messages to Anthropic format
        ChatFn->>Proxy: POST /api/llm-proxy<br/>x-api-key: {apiKey}<br/>anthropic-version: 2023-06-01<br/>X-LLM-Target-URL: {baseUrl}/v1/messages<br/>x-custom-*: {customHeaders}
    end
    
    Proxy->>Proxy: Extract target URL from header
    Proxy->>Proxy: Forward auth headers
    Proxy->>Proxy: Unwrap x-custom-* headers
    Proxy->>External: Forward request to external API
    External-->>Proxy: LLM Response
    Proxy-->>ChatFn: Proxied response
    
    alt OpenAI response
        ChatFn->>ChatFn: Parse choices[0].message
        ChatFn->>ChatFn: Extract tool_calls[]
    else Anthropic response
        ChatFn->>ChatFn: Parse content[] blocks
        ChatFn->>ChatFn: Extract tool_use blocks
        ChatFn->>ChatFn: Convert to ToolCall[] format
    end
    
    ChatFn-->>Agent: { content, toolCalls }
```

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:196-232, 304-352](), [apps/webuiapps/server/llmProxyPlugin.ts]()

### Custom Headers

Custom headers are specified as multi-line text in the format `Key: Value` and are automatically prefixed with `x-custom-` for proxy forwarding.

**Parsing Logic** ([llmClient.ts:18-32]()):
```typescript
function parseCustomHeaders(raw?: string): Record<string, string> {
  if (!raw) return {};
  const headers: Record<string, string> = {};
  for (const line of raw.split('\n')) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    const idx = trimmed.indexOf(':');
    if (idx > 0) {
      const key = trimmed.slice(0, idx).trim().toLowerCase();
      const val = trimmed.slice(idx + 1).trim();
      headers[`x-custom-${key}`] = val;
    }
  }
  return headers;
}
```

The proxy plugin unwraps these headers (removes `x-custom-` prefix) before forwarding to the external API.

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:17-32]()

---

## Multi-turn Tool Execution Pattern

The agent employs a sophisticated multi-turn pattern that enables complex workflows through iterative tool use. This pattern allows the agent to gather information, make decisions, and take actions across multiple LLM calls before delivering a final response.

### Execution Pattern Example

**User Request:** "Create a new article about AI in the blog app"

**Iteration 1:**
- Tool calls: `list_apps`
- Result: Discovers "blog" app is available

**Iteration 2:**
- Tool calls: `file_read("apps/blog/meta.yaml")`
- Result: Learns available actions (OPEN_WINDOW, REFRESH, etc.)

**Iteration 3:**
- Tool calls: `file_read("apps/blog/guide.md")`
- Result: Learns article schema: `{ id, title, content, date, tags[] }`

**Iteration 4:**
- Tool calls: `file_list("apps/blog/data/articles/")`
- Result: Discovers existing article IDs

**Iteration 5:**
- Tool calls: `file_write("apps/blog/data/articles/5.json", "{...article content...}")`
- Result: File written successfully

**Iteration 6:**
- Tool calls: `app_action("blog", "REFRESH", "{}")`
- Result: App notified to reload

**Iteration 7:**
- Tool calls: `respond_to_user({ character_expression: { content: "I've created the article...", emotion: "happy" }, ... })`
- Result: Message displayed to user, conversation ends

### Tool Call Accumulation

The agent tracks tool calls via `pendingToolCallsRef.current` to display a summary of actions taken.

**Tracking Logic** ([index.tsx:649, 755-766, 792, 825, 862]()):
```typescript
pendingToolCallsRef.current = [];  // Reset at conversation start

// During tool execution:
pendingToolCallsRef.current.push(`list_apps`);
pendingToolCallsRef.current.push(`file_read(...)`);
pendingToolCallsRef.current.push(`app_name/action_type`);

// When respond_to_user is called:
addMessage({
  ...message,
  toolCalls: pendingToolCallsRef.current.length > 0 
    ? [...pendingToolCallsRef.current] 
    : undefined
});
pendingToolCallsRef.current = [];  // Clear after display
```

The accumulated tool calls are displayed in a collapsible "Actions taken" section below the character's response.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:342, 649, 705-706, 755-766, 792, 825, 862]()

---

## User Action Queue

The agent processes user actions from VibeApps through an asynchronous queue system that prevents concurrent conversation loops and ensures actions are handled sequentially.

### User Action Flow

```mermaid
sequenceDiagram
    participant App as VibeApp (iframe)
    participant VibeContainer as vibeContainerMock
    participant Queue as actionQueueRef
    participant Processor as processActionQueue()
    participant Agent as runConversation()
    
    App->>VibeContainer: User clicks button<br/>postMessage({ action })
    VibeContainer->>VibeContainer: onUserAction() callback
    VibeContainer->>Queue: actionQueueRef.push(actionMsg)
    VibeContainer->>Processor: processActionQueue()
    
    Processor->>Processor: Check processingRef.current
    
    alt Already processing
        Processor-->>VibeContainer: Return (skip)
    else Not processing
        Processor->>Processor: Set processingRef.current = true
        loop While queue has items
            Processor->>Queue: actionQueueRef.shift()
            Processor->>Agent: runConversation(newHistory, config)
            Agent->>Agent: Execute multi-turn loop
            Agent-->>Processor: Conversation complete
        end
        Processor->>Processor: Set processingRef.current = false
    end
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:521-580]()

### Action Message Format

User actions are formatted as structured messages that inform the agent of the app context and action details.

**Format** ([index.tsx:575]()):
```
[User performed action in {app.displayName} (appName: {app.appName})] 
action_type: {action.action_type}, params: {JSON.stringify(action.params || {})}
```

**Example:**
```
[User performed action in Tic Tac Toe (appName: tictactoe)] 
action_type: PLAYER_MOVE, params: {"position":"0"}
```

The `appName` is explicitly provided so the agent knows which app to interact with, and the system prompt instructs the agent to respond by reading the app's `meta.yaml` to understand available actions.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:552-580]()

### Queue Implementation

| Component | Purpose | Location |
|-----------|---------|----------|
| **actionQueueRef** | Stores pending action messages | [index.tsx:522]() |
| **processingRef** | Prevents concurrent processing | [index.tsx:523]() |
| **processActionQueue()** | Drains queue sequentially | [index.tsx:525-549]() |
| **onUserAction()** | Subscription to app events | [index.tsx:552-580]() |
| **trigger_by filter** | Ignore agent-initiated actions (trigger_by === 2) | [index.tsx:570]() |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:521-580]()

---

## Session Isolation and State Management

The agent operates within session-scoped contexts that isolate chat history, memories, and app data for each character-mod combination. This ensures that conversations and data from different storylines do not interfere with each other.

### Session Path Construction

```mermaid
graph LR
    CharCollection["CharacterCollection<br/>{ activeId: string, items: {...} }"]
    ModCollection["ModCollection<br/>{ activeId: string, items: {...} }"]
    
    CharCollection --> ActiveChar["charCollection.activeId"]
    ModCollection --> ActiveMod["modCollection.activeId"]
    
    ActiveChar --> BuildPath["buildSessionPath(charId, modId)"]
    ActiveMod --> BuildPath
    
    BuildPath --> SessionPath["sessionPath<br/>e.g. 'char1/mod2'"]
    
    SessionPath --> SetPath["setSessionPath(sessionPath)"]
    SetPath --> GlobalContext["Global sessionPath context<br/>used by file operations"]
    
    SessionPath --> LoadChat["loadChatHistory(sessionPath)"]
    SessionPath --> SaveChat["saveChatHistory(sessionPath, ...)"]
    SessionPath --> LoadMem["loadMemories(sessionPath)"]
    SessionPath --> FileTool["executeFileTool()<br/>(automatically scoped)"]
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:296-313, 395-426](), [apps/webuiapps/src/lib/chatHistoryStorage.ts](), [apps/webuiapps/src/lib/sessionPath.ts]()

### Session-scoped Data

Each session path (`{charId}/{modId}`) isolates:

| Data Type | Storage Location | Purpose |
|-----------|-----------------|---------|
| **Chat History** | `~/.openroom/sessions/{charId}/{modId}/chat.json` | Full conversation with tool calls |
| **Display Messages** | localStorage + session file | UI-friendly message format with emotions |
| **Memories** | `~/.openroom/sessions/{charId}/{modId}/memories/{timestamp}.json` | Saved conversational memories |
| **App Data** | `~/.openroom/sessions/{charId}/{modId}/apps/{appName}/data/` | App-specific files (scoped by NAS paths) |
| **Suggested Replies** | In-memory + chat cache | Quick reply buttons |
| **Current Emotion** | In-memory (ephemeral) | Active character emotion state |

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313, 316-422](), [apps/webuiapps/src/lib/chatHistoryStorage.ts](), [apps/webuiapps/src/lib/memoryManager.ts](), [apps/webuiapps/src/lib/fileTools.ts]()

### Session Reset

The `handleResetSession()` function performs a complete session wipe, clearing all associated data and UI state.

**Reset Operations** ([index.tsx:457-500]()):
1. Call `/api/session-reset?path={sessionPath}` (DELETE) to clear server-side directory
2. Remove localStorage cache: `openroom_chat_{sessionPath}`
3. Clear in-memory state: `messages`, `chatHistory`, `suggestedReplies`, `memories`, `currentEmotion`
4. Close all app windows via `closeAllWindows()`
5. Reset mod state via `modManager.reset()`
6. Persist reset mod state to collection
7. Re-seed prologue and opening replies via `seedPrologue()`
8. Re-seed meta files via `seedMetaFiles()`

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:456-500]()

---

## Logging and Debugging

The agent includes comprehensive logging throughout the conversation loop to aid debugging and monitoring.

### Log Categories

| Category | Purpose | Examples |
|----------|---------|----------|
| **LLM** | Request/response tracking | Provider, model, message count, response status |
| **ToolLog** | Tool execution tracking | Tool definitions sent, tool calls received, tool names |
| **ChatPanel** | UI and flow events | User actions, errors, configuration |

**Key Logging Points:**
- LLM request construction ([llmClient.ts:189-195, 290-303]())
- Tool calls sent to LLM ([llmClient.ts:189, 290]())
- Tool calls received from LLM ([llmClient.ts:218-227, 343-350]())
- User action events ([index.tsx:566]())
- File tool execution errors ([index.tsx:777-785]())
- General errors ([index.tsx:543, 609]())

**Sources:** [apps/webuiapps/src/lib/llmClient.ts:157-227, 290-350](), [apps/webuiapps/src/components/ChatPanel/index.tsx:543, 566, 609, 777-785](), [apps/webuiapps/src/lib/logger.ts]()

---

