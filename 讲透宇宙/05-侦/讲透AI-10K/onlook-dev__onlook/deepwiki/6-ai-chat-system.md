<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 6 AI & Chat System · fetched 2026-11-19 -->

# AI & Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/client/public/onlook-preload-script.js](apps/web/client/public/onlook-preload-script.js)
- [apps/web/client/src/app/_components/hero/create.tsx](apps/web/client/src/app/_components/hero/create.tsx)
- [apps/web/client/src/app/api/chat/helpers/index.ts](apps/web/client/src/app/api/chat/helpers/index.ts)
- [apps/web/client/src/app/api/chat/helpers/stream.ts](apps/web/client/src/app/api/chat/helpers/stream.ts)
- [apps/web/client/src/app/api/chat/helpers/usage.ts](apps/web/client/src/app/api/chat/helpers/usage.ts)
- [apps/web/client/src/app/api/chat/route.ts](apps/web/client/src/app/api/chat/route.ts)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx)
- [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx](apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx)
- [apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx](apps/web/client/src/app/project/[id]/_hooks/use-start-project.tsx)
- [apps/web/client/src/components/store/editor/chat/context.ts](apps/web/client/src/components/store/editor/chat/context.ts)
- [apps/web/client/src/components/tools/tools.ts](apps/web/client/src/components/tools/tools.ts)
- [packages/ai/src/chat/providers.ts](packages/ai/src/chat/providers.ts)
- [packages/ai/src/prompt/provider.ts](packages/ai/src/prompt/provider.ts)
- [packages/ai/src/tools/classes/upload-image.ts](packages/ai/src/tools/classes/upload-image.ts)
- [packages/db/src/defaults/index.ts](packages/db/src/defaults/index.ts)
- [packages/db/src/defaults/user-settings.ts](packages/db/src/defaults/user-settings.ts)
- [packages/models/src/chat/message/context.ts](packages/models/src/chat/message/context.ts)
- [packages/models/src/llm/index.ts](packages/models/src/llm/index.ts)

</details>



## Purpose and Scope

The AI & Chat System provides conversational AI capabilities for the Onlook editor, enabling users to interact with their codebase through natural language. This system supports multiple chat modes (Edit, Create, Ask, Fix), integrates with Large Language Models (LLMs) through OpenRouter, manages conversation context, executes code-modifying tools, and renders AI responses in the UI.

For information about the editor's state management and interaction handling, see [Editor Engine Architecture](#4). For details on file system operations performed by AI tools, see [File System Architecture](#5.1).

---

## System Architecture

The AI & Chat System is organized into several interconnected layers:

```mermaid
graph TB
    subgraph "User Interface Layer"
        ChatInput["ChatInput Component<br/>[chat-input/index.tsx]"]
        MessageList["MessageList Component"]
        ToolDisplays["Tool Display Components<br/>Code/Bash/Search Results"]
    end
    
    subgraph "State Management"
        ChatContext["ChatContext<br/>[chat/context.ts]"]
        ConversationManager["ConversationManager"]
        ChatStore["Chat Store State"]
    end
    
    subgraph "API Layer"
        ChatRoute["POST /api/chat<br/>[api/chat/route.ts]"]
        UsageLimit["checkMessageLimit()<br/>incrementUsage()"]
        StreamResponse["streamResponse()"]
    end
    
    subgraph "AI Processing"
        PromptHydration["getHydratedUserMessage()<br/>[prompt/provider.ts]"]
        SystemPrompts["System Prompts<br/>SYSTEM_PROMPT<br/>CREATE_NEW_PAGE_SYSTEM_PROMPT<br/>ASK_MODE_SYSTEM_PROMPT"]
        RootAgent["createRootAgentStream()"]
    end
    
    subgraph "LLM Integration"
        InitModel["initModel()<br/>[chat/providers.ts]"]
        OpenRouter["OpenRouter Provider<br/>createOpenRouter()"]
        ModelConfig["ModelConfig<br/>OPENROUTER_MODELS"]
    end
    
    subgraph "Tool Execution"
        ToolHandler["handleToolCall()<br/>[tools/tools.ts]"]
        ToolClasses["Tool Classes<br/>WriteFileTool<br/>SearchReplaceTool<br/>UploadImageTool<br/>TerminalTool"]
        EditorEngine["EditorEngine<br/>Sandbox Access"]
    end
    
    subgraph "Data Persistence"
        TrpcClient["tRPC Client"]
        ChatMutations["api.chat.message.<br/>replaceConversationMessages()"]
    end
    
    ChatInput --> ChatContext
    ChatInput --> ConversationManager
    ConversationManager --> ChatStore
    ChatStore --> ChatRoute
    
    ChatRoute --> UsageLimit
    UsageLimit --> StreamResponse
    StreamResponse --> RootAgent
    
    RootAgent --> PromptHydration
    RootAgent --> SystemPrompts
    PromptHydration --> ChatContext
    
    RootAgent --> InitModel
    InitModel --> OpenRouter
    OpenRouter --> ModelConfig
    
    RootAgent --> ToolHandler
    ToolHandler --> ToolClasses
    ToolClasses --> EditorEngine
    
    StreamResponse --> MessageList
    MessageList --> ToolDisplays
    
    StreamResponse --> ChatMutations
    ChatMutations --> TrpcClient
```

**Diagram: Overall AI & Chat System Architecture**

The system follows this flow:
1. User input is captured by `ChatInput` and enriched with context from `ChatContext`
2. The `/api/chat` route validates usage limits and initiates streaming
3. Messages are hydrated with context and system prompts
4. LLM provider is initialized with appropriate model configuration
5. AI generates responses and tool calls via `createRootAgentStream()`
6. Tools execute code changes through `EditorEngine`
7. Responses stream back to UI components for rendering
8. Conversation state is persisted to database via tRPC

**Sources:** [apps/web/client/src/app/api/chat/route.ts:1-123](), [packages/ai/src/prompt/provider.ts:1-162](), [apps/web/client/src/components/store/editor/chat/context.ts:1-442](), [packages/ai/src/chat/providers.ts:1-55]()

---

## Message Context System

The context system enriches AI conversations with relevant information about the user's codebase. Six context types are defined in [packages/models/src/chat/message/context.ts:3-64]():

| Context Type | Description | Key Properties |
|-------------|-------------|----------------|
| `FILE` | Full file content | `path`, `content`, `branchId` |
| `HIGHLIGHT` | Selected code segment | `path`, `content`, `start`, `end`, `oid`, `branchId` |
| `IMAGE` | User-provided images | `content`, `mimeType`, `source`, `path?`, `branchId?` |
| `ERROR` | Runtime/build errors | `content`, `branchId` |
| `BRANCH` | Branch metadata | `branch`, `content` |
| `AGENT_RULE` | Custom AI instructions | `path`, `content` |

```mermaid
graph LR
    subgraph "Context Sources"
        SelectedElements["Selected DOM Elements"]
        ErrorLog["Error Log"]
        ImageUpload["User Image Upload"]
        AgentFiles["agents.md / claude.md"]
    end
    
    subgraph "Context Generation"
        GetHighlighted["getHighlightedContext()<br/>[context.ts:223-247]"]
        GetFile["getFileContext()<br/>[context.ts:163-193]"]
        GetError["getErrorContext()<br/>[context.ts:314-333]"]
        GetAgentRule["getAgentRuleContext()<br/>[context.ts:282-312]"]
    end
    
    subgraph "Context Storage"
        ChatContext["ChatContext._context<br/>MessageContext[]"]
    end
    
    subgraph "Context Hydration"
        GetRefreshed["getRefreshedContext()<br/>[context.ts:126-161]"]
        GetHydrated["getHydratedUserMessage()<br/>[prompt/provider.ts:56-141]"]
    end
    
    SelectedElements --> GetHighlighted
    SelectedElements --> GetFile
    ErrorLog --> GetError
    ImageUpload --> ChatContext
    AgentFiles --> GetAgentRule
    
    GetHighlighted --> ChatContext
    GetFile --> ChatContext
    GetError --> ChatContext
    GetAgentRule --> ChatContext
    
    ChatContext --> GetRefreshed
    GetRefreshed --> GetHydrated
```

**Diagram: Context Flow from Sources to Hydration**

### Context Lifecycle

**Generation:** Context is automatically generated when users select elements ([context.ts:25-44]()), triggering a MobX reaction that:
1. Extracts highlighted code via `getHighlightedContext()` using element OIDs
2. Retrieves full file content via `getFileContext()` 
3. Adds branch metadata via `getBranchContext()`
4. Preserves manually-added images and code editor highlights

**Deduplication:** The `addContexts()` method ([context.ts:54-78]()) deduplicates contexts by creating maps keyed on:
- Files: `${path}::${branchId}`
- Highlights: `${path}::${start}::${end}::${branchId}`

**Refreshing:** Before sending to LLM, `getRefreshedContext()` ([context.ts:126-161]()) re-reads file content to ensure latest state, particularly for `FILE` and `HIGHLIGHT` contexts linked to specific `oid` values.

**Hydration:** The `getHydratedUserMessage()` function ([prompt/provider.ts:56-141]()) wraps context in XML tags for the LLM:
- `<context>` - Full files with highlighted sections
- `<truncated-context>` - Abbreviated files for older messages
- `<error>` - Runtime/build errors
- `<local-images>` - Images already in project
- `<available-images>` - New images to upload
- `<instruction>` - User's message

**Sources:** [apps/web/client/src/components/store/editor/chat/context.ts:16-442](), [packages/ai/src/prompt/provider.ts:56-141](), [packages/models/src/chat/message/context.ts:1-64]()

---

## Chat API Endpoint

The `/api/chat` route ([api/chat/route.ts:10-122]()) handles all AI conversation requests:

```mermaid
sequenceDiagram
    participant Client
    participant ChatRoute as "POST /api/chat"
    participant Auth as "getSupabaseUser()"
    participant Usage as "checkMessageLimit()<br/>incrementUsage()"
    participant Stream as "streamResponse()"
    participant RootAgent as "createRootAgentStream()"
    participant DB as "tRPC Mutations"
    
    Client->>ChatRoute: POST with messages, chatType
    ChatRoute->>Auth: Verify user
    Auth-->>ChatRoute: User ID
    ChatRoute->>Usage: Check limits
    
    alt Limit exceeded
        Usage-->>Client: 402 Error + usage info
    else Limit OK
        Usage->>Stream: Start streaming
        Stream->>Usage: incrementUsage()
        Stream->>RootAgent: Create AI stream
        RootAgent-->>Stream: Stream parts
        Stream-->>Client: Stream response
        Stream->>DB: replaceConversationMessages()
    end
```

**Diagram: Chat API Request Flow**

### Request Processing

**Authentication:** The route calls `getSupabaseUser()` ([api/chat/route.ts:12]()) to verify the request. Unauthorized requests return 401.

**Usage Limiting:** `checkMessageLimit()` enforces per-user rate limits based on subscription tier. If exceeded, returns 402 with current usage data ([api/chat/route.ts:22-39]()).

**Stream Setup:** `streamResponse()` ([api/chat/route.ts:54-122]()) performs these steps:
1. Extract `messages`, `chatType`, `conversationId`, `projectId` from request body
2. Increment usage record with trace ID for tracking
3. Call `createRootAgentStream()` with conversation parameters
4. Convert AI stream to UI message stream with metadata
5. Store final messages to database on completion

**Error Handling:** If stream setup fails after incrementing usage, `decrementUsage()` reverts the usage record ([api/chat/route.ts:114-120]()).

**Sources:** [apps/web/client/src/app/api/chat/route.ts:10-122]()

---

## LLM Provider Integration

The system initializes language models through `initModel()` ([chat/providers.ts:12-46]()):

```typescript
interface ModelConfig {
    model: LanguageModel;
    providerOptions?: Record<string, any>;
    headers?: Record<string, string>;
    maxOutputTokens: number;
}
```

### OpenRouter Provider

OpenRouter serves as the primary LLM provider, configured in [chat/providers.ts:48-54]():

```mermaid
graph TB
    InitModel["initModel()<br/>provider: LLMProvider<br/>model: OPENROUTER_MODELS"]
    
    GetProvider["getOpenRouterProvider()<br/>createOpenRouter()"]
    
    Config["ModelConfig"]
    
    subgraph "OpenRouter Models"
        Claude45["CLAUDE_4_5_SONNET<br/>200k max tokens"]
        Claude35["CLAUDE_3_5_HAIKU<br/>200k max tokens"]
        GPT5["OPEN_AI_GPT_5<br/>400k max tokens"]
        GPT5Mini["OPEN_AI_GPT_5_MINI<br/>400k max tokens"]
        GPT5Nano["OPEN_AI_GPT_5_NANO<br/>400k max tokens"]
    end
    
    InitModel --> GetProvider
    GetProvider --> Config
    
    Config --> Claude45
    Config --> Claude35
    Config --> GPT5
    Config --> GPT5Mini
    Config --> GPT5Nano
```

**Diagram: LLM Provider Configuration**

### Provider Configuration

**Headers:** OpenRouter requests include:
- `HTTP-Referer: "https://onlook.com"`
- `X-Title: "Onlook"`

**Provider Options:**
- `openrouter.transforms: ['middle-out']` - Enables response optimization
- `anthropic.cacheControl: { type: 'ephemeral' }` - For Claude models only ([chat/providers.ts:31-34]())

**Max Tokens:** Defined in `MODEL_MAX_TOKENS` ([models/src/llm/index.ts:34-40]()):
- Claude models: 200,000 tokens
- GPT-5 family: 400,000 tokens

**Environment:** Requires `OPENROUTER_API_KEY` environment variable ([.env.example:10]()).

**Sources:** [packages/ai/src/chat/providers.ts:1-55](), [packages/models/src/llm/index.ts:1-41](), [apps/web/client/.env.example:9-10]()

---

## Prompt Generation

System prompts define AI behavior for different chat modes. All prompts are assembled in [prompt/provider.ts:18-41]():

### System Prompt Functions

| Function | Purpose | XML Tags |
|----------|---------|----------|
| `getSystemPrompt()` | Base instructions for all modes | `<role>`, `<shell>` |
| `getCreatePageSystemPrompt()` | Create mode with base prompt | `<create-system-prompt>` |
| `getAskModeSystemPrompt()` | Read-only Q&A mode | `<role>` |
| `getSuggestionSystemPrompt()` | Message suggestions | `<role>` |

### Context Hydration

The `getHydratedUserMessage()` function ([prompt/provider.ts:56-141]()) transforms user messages with context:

```mermaid
graph TB
    UserMessage["User Message<br/>text + parts"]
    Context["MessageContext[]<br/>from ChatContext"]
    
    Hydrate["getHydratedUserMessage()"]
    
    subgraph "Context Processing"
        FileProc["FileContext.getFilesContent()"]
        HighlightProc["FileContext.getFilesContent()"]
        ErrorProc["ErrorContext.getErrorsContent()"]
        AgentProc["AgentRuleContext.getAgentRulesContent()"]
        BranchProc["BranchContext.getBranchesContent()"]
        ImageProc["ImageContext.toFileUIParts()"]
    end
    
    subgraph "XML Wrapped Output"
        ContextXML["<context>Full files</context>"]
        ErrorXML["<error>Error details</error>"]
        AgentXML["<agent-rules>Custom rules</agent-rules>"]
        BranchXML["<branch>Branch info</branch>"]
        LocalImageXML["<local-images>Existing images</local-images>"]
        AvailImageXML["<available-images>New images</available-images>"]
        InstructionXML["<instruction>User text</instruction>"]
    end
    
    FinalMessage["ChatMessage<br/>with hydrated content"]
    
    UserMessage --> Hydrate
    Context --> Hydrate
    
    Hydrate --> FileProc
    Hydrate --> ErrorProc
    Hydrate --> AgentProc
    Hydrate --> BranchProc
    Hydrate --> ImageProc
    
    FileProc --> ContextXML
    ErrorProc --> ErrorXML
    AgentProc --> AgentXML
    BranchProc --> BranchXML
    ImageProc --> LocalImageXML
    ImageProc --> AvailImageXML
    
    ContextXML --> FinalMessage
    ErrorXML --> FinalMessage
    AgentXML --> FinalMessage
    BranchXML --> FinalMessage
    LocalImageXML --> FinalMessage
    AvailImageXML --> FinalMessage
    InstructionXML --> FinalMessage
```

**Diagram: Message Hydration Process**

### Truncation Strategy

To manage token limits, older user messages receive truncated context ([prompt/provider.ts:74-88]()):
- **Last User Message:** Full context with all files and highlights
- **Previous Messages:** Truncated context showing only file paths via `FileContext.getTruncatedFilesContent()`

This optimization preserves conversation history while reducing token consumption.

**Sources:** [packages/ai/src/prompt/provider.ts:1-162]()

---

## Tool Execution System

AI tools enable code modifications, terminal commands, and file operations. The system uses a class-based tool architecture:

```mermaid
graph TB
    subgraph "Tool Infrastructure"
        ToolCall["ToolCall from LLM<br/>toolName + input"]
        HandleTool["handleToolCall()<br/>[tools/tools.ts:6-37]"]
        GetToolClasses["getToolClassesFromType()<br/>chatMode"]
    end
    
    subgraph "Tool Classes"
        WriteFile["WriteFileTool<br/>write_file"]
        SearchReplace["SearchReplaceTool<br/>search_replace"]
        Terminal["TerminalTool<br/>terminal"]
        UploadImage["UploadImageTool<br/>upload_image"]
        WebSearch["WebSearchTool<br/>web_search"]
    end
    
    subgraph "Execution"
        Validate["parameters.parse()<br/>Zod validation"]
        ToolInstance["new Tool()"]
        Handle["tool.handle()<br/>editorEngine"]
        Output["Tool Output"]
    end
    
    subgraph "Editor Integration"
        EditorEngine["EditorEngine"]
        Sandbox["SandboxManager"]
        FileSystem["CodeFileSystem"]
    end
    
    ToolCall --> HandleTool
    HandleTool --> GetToolClasses
    GetToolClasses --> WriteFile
    GetToolClasses --> SearchReplace
    GetToolClasses --> Terminal
    GetToolClasses --> UploadImage
    GetToolClasses --> WebSearch
    
    WriteFile --> Validate
    Validate --> ToolInstance
    ToolInstance --> Handle
    Handle --> EditorEngine
    EditorEngine --> Sandbox
    Sandbox --> FileSystem
    FileSystem --> Output
    
    Output --> HandleTool
```

**Diagram: Tool Execution Architecture**

### Tool Execution Flow

The `handleToolCall()` function ([tools/tools.ts:6-37]()) orchestrates tool execution:

1. **Mode Validation:** Checks if tool is available in current `chatMode` (Edit, Create, Ask, Fix)
2. **Input Validation:** Parses tool input against Zod schema (`tool.parameters.parse()`)
3. **Instantiation:** Creates new tool instance
4. **Execution:** Calls `tool.handle(validatedInput, editorEngine)`
5. **Result Streaming:** Adds tool result to UI stream with `addToolResult()`

### Example: UploadImageTool

The `UploadImageTool` ([tools/classes/upload-image.ts:14-133]()) demonstrates full tool lifecycle:

**Schema Definition:**
```typescript
static readonly parameters = z.object({
    image_id: z.string(),
    destination_path: z.string().optional(),
    filename: z.string().optional(),
    branchId: BRANCH_ID_SCHEMA,
});
```

**Handle Method:**
1. Retrieves sandbox for specified `branchId`
2. Searches conversation messages for `ImageMessageContext` matching `image_id`
3. Validates image is not already local (`source !== 'local'`)
4. Converts base64 to `Uint8Array` 
5. Writes to sandbox via `sandbox.writeFile(fullPath, binaryData)`

**Error Handling:** If image is local, throws descriptive error instructing LLM to reference existing path directly ([upload-image.ts:80-85]()).

**Sources:** [apps/web/client/src/components/tools/tools.ts:1-38](), [packages/ai/src/tools/classes/upload-image.ts:14-133]()

---

## Chat Input Component

The `ChatInput` component ([chat-input/index.tsx:48-490]()) provides the user interface for message composition:

```mermaid
graph TB
    subgraph "Input Elements"
        Textarea["Textarea<br/>textareaRef"]
        ContextPills["InputContextPills"]
        ActionButtons["ActionButtons<br/>Image/Screenshot"]
        ModeToggle["ChatModeToggle<br/>Edit/Ask"]
        SendButton["Send Button<br/>ArrowRight Icon"]
    end
    
    subgraph "State Management"
        InputValue["inputValue state"]
        IsComposing["isComposing state"]
        IsDragging["isDragging state"]
        EditorEngine["useEditorEngine()"]
    end
    
    subgraph "Event Handlers"
        HandleKeyDown["handleKeyDown()<br/>Enter to send"]
        HandlePaste["handlePaste()<br/>Image extraction"]
        HandleDrop["handleDrop()<br/>Drag & drop images"]
        HandleImageEvents["handleImageEvents()<br/>Process files"]
    end
    
    subgraph "Context Operations"
        ValidateLimit["validateImageLimit()"]
        ProcessImage["processImageFile()<br/>Compress & convert"]
        AddContexts["editorEngine.chat.context.addContexts()"]
    end
    
    Textarea --> InputValue
    Textarea --> HandleKeyDown
    Textarea --> HandlePaste
    
    ActionButtons --> HandleImageEvents
    ContextPills --> EditorEngine
    
    HandleKeyDown --> SendButton
    HandlePaste --> HandleImageEvents
    HandleDrop --> HandleImageEvents
    
    HandleImageEvents --> ValidateLimit
    ValidateLimit --> ProcessImage
    ProcessImage --> AddContexts
```

**Diagram: Chat Input Component Architecture**

### Key Features

**Multimodal Input:** Supports text, images via paste/drag-drop, and screenshots ([chat-input/index.tsx:177-362]()):
- **Paste:** Extracts images from `clipboardData.items`
- **Drag & Drop:** Handles both external files and internal drags from image panel
- **Screenshot:** Captures current frame via `frame.view.captureScreenshot()`

**Image Processing:** 
1. Validates against limit via `validateImageLimit()` (max 5 images per `NU_DEFAULT.CHAT_SETTINGS.maxImages`)
2. Compresses with `compressImageInBrowser()` to reduce size
3. Converts to base64 data URL
4. Creates `ImageMessageContext` with metadata

**Context Display:** The `InputContextPills` component ([input-context-pills.tsx:39-83]()) renders active contexts sorted by type:
```
Branch → File → Highlight → Error → Agent Rule → Image
```

**Keyboard Handling:**
- **Enter:** Sends message (without Shift)
- **Tab:** Navigates suggestions if available
- **IME Composition:** Respects `isComposing` state to prevent premature submission

**Sources:** [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx:48-490](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/context-pills/input-context-pills.tsx:1-83]()

---

## Chat Modes

The system supports four distinct chat modes defined in `ChatType` enum:

| Mode | Purpose | System Prompt | Tool Availability |
|------|---------|---------------|-------------------|
| `EDIT` | Modify existing code | `getSystemPrompt()` | All tools enabled |
| `CREATE` | Generate new pages/components | `getCreatePageSystemPrompt()` | All tools enabled |
| `ASK` | Read-only Q&A | `getAskModeSystemPrompt()` | Limited toolset |
| `FIX` | Debug errors | `getSystemPrompt()` + error context | All tools enabled |

### Mode-Specific Behavior

**ASK Mode:**
- No usage increment ([api/chat/route.ts:74-76]())
- Restricted tool access (validated in [tools/tools.ts:13-21]())
- Read-only operations only
- Error displayed if user attempts restricted tools

**CREATE Mode:**
- Includes style guide context via `getDefaultStyleGuideContext()` ([context.ts:395-428]())
- Adds `page.tsx` content via `getDefaultPageContext()` ([context.ts:353-393]())
- Creates new conversation automatically
- Triggered from landing page create flow ([use-start-project.tsx:89-145]())

**FIX Mode:**
- Automatically adds error context via `getErrorContext()` ([context.ts:314-333]())
- Groups errors by branch for clarity
- Provides error source and content

**EDIT Mode:**
- Default mode for general editing
- Full tool access
- All context types available

**Sources:** [packages/models/src/chat/index.ts](), [apps/web/client/src/app/api/chat/route.ts:74-76](), [apps/web/client/src/components/store/editor/chat/context.ts:93-104]()

---

## Message Persistence

Conversations are persisted to Supabase via tRPC mutations:

```mermaid
graph LR
    subgraph "Stream Completion"
        OnFinish["onFinish callback<br/>[api/chat/route.ts:99-110]"]
        Filter["Filter user/assistant<br/>messages"]
        ToDbMessage["toDbMessage()<br/>Convert to DB format"]
    end
    
    subgraph "tRPC Layer"
        ReplaceMessages["api.chat.message.<br/>replaceConversationMessages()"]
        TrpcServer["tRPC Server Router"]
    end
    
    subgraph "Database"
        Supabase["Supabase PostgreSQL<br/>messages table"]
    end
    
    OnFinish --> Filter
    Filter --> ToDbMessage
    ToDbMessage --> ReplaceMessages
    ReplaceMessages --> TrpcServer
    TrpcServer --> Supabase
```

**Diagram: Message Persistence Flow**

### Persistence Strategy

**Atomic Replacement:** The `replaceConversationMessages()` mutation ([api/chat/route.ts:106-109]()) replaces all messages for a conversation atomically, ensuring consistency even during streaming failures.

**Message Filtering:** Only `user` and `assistant` role messages are persisted. System messages and intermediate states are excluded ([api/chat/route.ts:102-104]()).

**Metadata Preservation:** Each message stores:
- `createdAt` timestamp
- `conversationId` reference
- `context` array with all context types
- `checkpoints` for undo/redo
- `finishReason` and `usage` statistics

**Sources:** [apps/web/client/src/app/api/chat/route.ts:99-110]()

---

## Environment Configuration

The AI system requires several environment variables defined in [.env.example:1-88]():

### Required Variables

```
OPENROUTER_API_KEY="<Your OpenRouter API key>"
CSB_API_KEY="<Your CodeSandbox API key>"
NEXT_PUBLIC_SUPABASE_URL="http://127.0.0.1:54321"
NEXT_PUBLIC_SUPABASE_ANON_KEY="<Supabase anon key>"
SUPABASE_SERVICE_ROLE_KEY="<Supabase service role key>"
```

### Optional AI Features

**Alternative Providers:**
```
ANTHROPIC_API_KEY="<Direct Anthropic access>"
OPENAI_API_KEY="<Direct OpenAI access>"
GOOGLE_AI_STUDIO_API_KEY="<Google AI Studio>"
```

**Fast Apply Models:**
```
MORPH_API_KEY="<MorphLLM for code resolution>"
RELACE_API_KEY="<Relace for code resolution>"
```

**Tool Extensions:**
```
FIRECRAWL_API_KEY="<Website scraping>"
EXA_API_KEY="<Web search>"
```

**Observability:**
```
LANGFUSE_SECRET_KEY="<LLM telemetry>"
LANGFUSE_PUBLIC_KEY="<Public key>"
LANGFUSE_BASEURL="<Langfuse endpoint>"
```

**Sources:** [apps/web/client/.env.example:1-88](), [apps/web/client/src/env.ts:1-168]()

---

## Usage Tracking & Rate Limiting

The system enforces usage limits based on subscription tiers:

```mermaid
sequenceDiagram
    participant Client
    participant CheckLimit as "checkMessageLimit()"
    participant GetUsage as "getUsage()"
    participant Increment as "incrementUsage()"
    participant RateLimit as "Rate Limit Record"
    participant DB as "Database"
    
    Client->>CheckLimit: Request
    CheckLimit->>GetUsage: Check current usage
    GetUsage->>DB: Query usage record
    DB-->>GetUsage: Usage data
    
    alt Limit exceeded
        GetUsage-->>CheckLimit: { exceeded: true }
        CheckLimit-->>Client: 402 Error
    else Limit OK
        CheckLimit-->>Client: Continue
        Client->>Increment: Process message
        Increment->>RateLimit: Create limit record
        RateLimit->>DB: Store usage
        DB-->>Increment: { usageRecordId, rateLimitId }
    end
```

**Diagram: Usage Tracking Flow**

### Limit Enforcement

**Check Point:** Usage is validated at the start of each request ([api/chat/route.ts:22-39]()).

**Increment Timing:** Usage is incremented after validation but before streaming starts ([api/chat/route.ts:75]()). This prevents abuse from concurrent requests.

**Error Handling:** If streaming setup fails, `decrementUsage()` reverts the increment ([api/chat/route.ts:118]()).

**Metadata:** Usage records include:
- `traceId` - Tracks individual messages through LLM telemetry
- Token counts from LLM response
- Timestamp for rate window calculations

**Sources:** [apps/web/client/src/app/api/chat/route.ts:22-39,65-122]()

---

## Integration with Editor Engine

The AI system deeply integrates with the editor through `EditorEngine`:

```mermaid
graph TB
    subgraph "Chat Subsystem"
        ChatManager["editorEngine.chat"]
        ChatContext["chat.context"]
        ChatConversation["chat.conversation"]
    end
    
    subgraph "Editor State"
        StateManager["editorEngine.state<br/>chatMode"]
        Elements["editorEngine.elements<br/>selected"]
        Frames["editorEngine.frames<br/>selected"]
    end
    
    subgraph "Code Execution"
        Branches["editorEngine.branches"]
        Sandbox["editorEngine.activeSandbox"]
        CodeEditor["branchData.codeEditor"]
    end
    
    subgraph "Tool Integration"
        Tools["Tool Classes"]
        WriteFile["WriteFileTool"]
        Terminal["TerminalTool"]
    end
    
    ChatContext --> Elements
    ChatContext --> Frames
    ChatManager --> StateManager
    
    Tools --> Branches
    Tools --> Sandbox
    WriteFile --> CodeEditor
    Terminal --> Sandbox
```

**Diagram: Editor Engine Integration Points**

### Integration Points

**Context Reactions:** `ChatContext.init()` ([context.ts:24-44]()) sets up MobX reactions to automatically update context when:
- User selects different elements
- User switches frames
- Element properties change

**Branch Coordination:** Tools receive `branchId` parameters and access branch-specific sandboxes via `editorEngine.branches.getSandboxById()` ([upload-image.ts:41-44]()).

**State Synchronization:** Chat mode stored in `editorEngine.state.chatMode` ([chat-input/index.tsx:63,385-387]()) determines:
- Available tools
- System prompt selection
- Usage increment behavior

**File Operations:** Code-modifying tools operate through `SandboxManager` which:
- Maintains virtual file system
- Syncs changes to remote provider
- Triggers hot module reload

**Sources:** [apps/web/client/src/components/store/editor/chat/context.ts:20-44](), [packages/ai/src/tools/classes/upload-image.ts:36-94](), [apps/web/client/src/app/project/[id]/_components/right-panel/chat-tab/chat-input/index.tsx:63,385-387]()

---

