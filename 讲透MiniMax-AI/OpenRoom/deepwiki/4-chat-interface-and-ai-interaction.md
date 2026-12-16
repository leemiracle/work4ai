<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 4 Chat Interface and AI Interaction · fetched 2026-12-14 -->

# Chat Interface and AI Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)

</details>



## Purpose and Scope

This document covers the ChatPanel component, which provides the user-facing chat interface for interacting with AI characters in OpenRoom. It explains how the panel manages conversation state, integrates with character and mod systems, and coordinates AI responses through tool execution.

For detailed information about specific subsystems:
- Chat UI component structure and rendering → see [Chat UI Components](#4.1)
- The `runConversation` multi-turn loop → see [Conversation Loop](#4.2)
- Character personas and emotion display → see [Character System](#4.3)
- Story progression with mods and stages → see [Story Progression System](#4.4)
- LLM provider configuration and API calls → see [LLM Integration](#5.1)
- Tool execution details → see [Tool Execution System](#5.2)

---

## Component Architecture

The `ChatPanel` component ([apps/webuiapps/src/components/ChatPanel/index.tsx:292-1109]()) serves as the central hub for AI chat interactions. It manages multiple concerns: conversation state, character/mod selection, LLM configuration, and tool execution orchestration.

### ChatPanel State Structure

```mermaid
graph TB
    subgraph "ChatPanel Component"
        Props["Props<br/>{onClose, visible}"]
        
        subgraph "Configuration State"
            LLMConfig["config: LLMConfig | null<br/>(provider, apiKey, baseUrl, model)"]
            ImageGenConfig["imageGenConfig: ImageGenConfig | null<br/>(provider, apiKey, model)"]
        end
        
        subgraph "Character & Mod State"
            CharCollection["charCollection: CharacterCollection<br/>(activeId, items)"]
            ActiveChar["character: CharacterConfig<br/>getActiveCharacter()"]
            ModCollection["modCollection: ModCollection<br/>(activeId, items)"]
            ModManager["modManager: ModManager | null<br/>(stage tracking, targets)"]
        end
        
        subgraph "Session State"
            SessionPath["sessionPath: string<br/>buildSessionPath(charId, modId)"]
            Messages["messages: CharacterDisplayMessage[]<br/>(role, content, emotion, toolCalls)"]
            ChatHistory["chatHistory: ChatMessage[]<br/>(role, content, tool_calls)"]
            Memories["memories: MemoryEntry[]<br/>(title, content, timestamp)"]
        end
        
        subgraph "UI State"
            Input["input: string"]
            Loading["loading: boolean"]
            ShowSettings["showSettings: boolean"]
            SuggestedReplies["suggestedReplies: string[]"]
            CurrentEmotion["currentEmotion: string | undefined"]
            ShowCharPanel["showCharacterPanel: boolean"]
            ShowModPanel["showModPanel: boolean"]
        end
        
        CharCollection --> ActiveChar
        ModCollection --> ModManager
        CharCollection --> SessionPath
        ModCollection --> SessionPath
        SessionPath --> Messages
        SessionPath --> ChatHistory
        SessionPath --> Memories
    end
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:297-349]()

---

## Session-Based Isolation

The ChatPanel implements session-based isolation where each unique combination of character and mod creates a separate conversation context. This ensures that different storylines with the same character remain independent.

### Session Path Composition

| Component | Source | Example |
|-----------|--------|---------|
| Character ID | `charCollection.activeId` | `"char_alice"` |
| Mod ID | `modCollection.activeId` | `"mod_mystery"` |
| Session Path | `buildSessionPath(charId, modId)` | `"char_alice/mod_mystery"` |
| Chat History File | `~/.openroom/sessions/{sessionPath}/chat.json` | `~/.openroom/sessions/char_alice/mod_mystery/chat.json` |
| App Data | `~/.openroom/sessions/{sessionPath}/apps/` | `~/.openroom/sessions/char_alice/mod_mystery/apps/diary/data/` |
| Memories | `~/.openroom/sessions/{sessionPath}/memories/` | `~/.openroom/sessions/char_alice/mod_mystery/memories/` |

The session path is established on component mount ([apps/webuiapps/src/components/ChatPanel/index.tsx:312-313]()) and passed to `setSessionPath()` to scope all file operations:

```typescript
const sessionPath = buildSessionPath(charCollection.activeId, modCollection.activeId);
setSessionPath(sessionPath);
```

When the active character or mod changes, the effect at [apps/webuiapps/src/components/ChatPanel/index.tsx:396-426]() reloads the session-specific chat history and memories.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:312-313](), [apps/webuiapps/src/components/ChatPanel/index.tsx:396-426](), [apps/webuiapps/src/lib/chatHistoryStorage.ts]()

---

## Message Flow and Conversation Lifecycle

### User Message Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatPanel
    participant handleSend
    participant runConversation
    participant chat_llmClient
    participant ToolExecutors
    participant Messages_State
    
    User->>ChatPanel: "Type message + Enter"
    ChatPanel->>handleSend: "input text"
    handleSend->>Messages_State: "Add user DisplayMessage"
    handleSend->>handleSend: "chatHistory.push({role: 'user', content})"
    handleSend->>runConversation: "runConversation(newHistory, config)"
    
    loop "Multi-turn (max 10 iterations)"
        runConversation->>runConversation: "Build system prompt<br/>(character + mod + memories)"
        runConversation->>chat_llmClient: "chat(messages, tools, config)"
        chat_llmClient-->>runConversation: "response with toolCalls[]"
        
        alt "Has tool_calls"
            loop "For each tool_call"
                runConversation->>ToolExecutors: "Execute tool<br/>(file/memory/app/image/etc)"
                ToolExecutors-->>runConversation: "Tool result"
                runConversation->>runConversation: "Append tool message to context"
            end
            runConversation->>runConversation: "Continue loop with updated context"
        else "respond_to_user called"
            runConversation->>Messages_State: "Add assistant DisplayMessage<br/>(content, emotion, suggestedReplies)"
            runConversation->>ChatPanel: "Update suggestedReplies state"
            runConversation->>ChatPanel: "Update currentEmotion state"
            runConversation-->>handleSend: "Complete"
        end
    end
    
    handleSend->>ChatPanel: "setLoading(false)"
    ChatPanel->>User: "Display response + emotion"
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:583-620](), [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]()

### Key Functions in Message Flow

| Function | Location | Purpose |
|----------|----------|---------|
| `handleSend` | [apps/webuiapps/src/components/ChatPanel/index.tsx:583-620]() | Validates input, adds user message to state, initiates conversation |
| `runConversation` | [apps/webuiapps/src/components/ChatPanel/index.tsx:622-906]() | Multi-turn loop that calls LLM and executes tools until `respond_to_user` is called |
| `addMessage` | [apps/webuiapps/src/components/ChatPanel/index.tsx:506-508]() | Appends a `CharacterDisplayMessage` to the messages array for UI rendering |
| `buildSystemPrompt` | [apps/webuiapps/src/components/ChatPanel/index.tsx:171-208]() | Constructs system prompt from character, mod stage, available tools, and memories |

---

## Tool System Integration

The ChatPanel provides the AI agent with a comprehensive tool suite for interacting with the desktop environment, managing data, and controlling the narrative experience.

### Available Tool Categories

```mermaid
graph LR
    subgraph "Tool Definitions in ChatPanel"
        RespondTool["respond_to_user<br/>getRespondToUserToolDef()"]
        TargetTool["finish_target<br/>getFinishTargetToolDef()"]
        ListApps["list_apps<br/>getListAppsToolDefinition()"]
        AppAction["app_action<br/>getAppActionToolDefinition()"]
        FileTools["File Tools<br/>getFileToolDefinitions()"]
        MemoryTools["Memory Tools<br/>getMemoryToolDefinitions()"]
        ImageTools["Image Gen Tools<br/>getImageGenToolDefinitions()"]
    end
    
    subgraph "Tool Execution Handlers"
        RespondHandler["Display message + emotion<br/>[index.tsx:688-720]"]
        TargetHandler["ModManager.finishTarget()<br/>[index.tsx:722-750]"]
        ListAppsHandler["executeListApps()<br/>[index.tsx:753-761]"]
        FileHandler["executeFileTool()<br/>[index.tsx:764-788]"]
        MemoryHandler["executeMemoryTool()<br/>[index.tsx:824-848]"]
        ImageHandler["executeImageGenTool()<br/>[index.tsx:791-821]"]
        AppActionHandler["dispatchAgentAction()<br/>[index.tsx:851-894]"]
    end
    
    RespondTool --> RespondHandler
    TargetTool --> TargetHandler
    ListApps --> ListAppsHandler
    AppAction --> AppActionHandler
    FileTools --> FileHandler
    MemoryTools --> MemoryHandler
    ImageTools --> ImageHandler
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-165](), [apps/webuiapps/src/components/ChatPanel/index.tsx:630-638]()

### Mandatory Response Tool

Unlike typical chat systems, OpenRoom **requires** the AI to use the `respond_to_user` tool to send messages. This ensures structured responses with emotion and suggested replies:

```typescript
function getRespondToUserToolDef() {
  return {
    type: 'function' as const,
    function: {
      name: 'respond_to_user',
      description: 'Send a message to the user as the character. ALWAYS use this tool to respond — never output plain text.',
      parameters: {
        type: 'object' as const,
        properties: {
          character_expression: {
            type: 'object',
            properties: {
              content: { type: 'string', description: 'The message text (dialogue with optional action descriptions in parentheses)' },
              emotion: { type: 'string', description: 'Character emotion: happy, shy, peaceful, depressing, angry' }
            },
            required: ['content']
          },
          user_interaction: {
            type: 'object',
            properties: {
              suggested_replies: { type: 'array', items: { type: 'string' }, description: 'List of 3 suggested user replies (under 25 chars each)' }
            }
          }
        },
        required: ['character_expression']
      }
    }
  };
}
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:103-143]()

---

## User Action Queue

The ChatPanel listens for user actions from VibeApps and queues them for processing. This allows apps to trigger AI responses when users interact with them.

### User Action Processing Flow

```mermaid
graph TB
    AppWindow["App Window<br/>(VibeApp in iframe)"]
    UserClick["User clicks in app"]
    PostMessage["postMessage to parent"]
    VibeContainer["vibeContainerMock.ts<br/>onUserAction()"]
    ChatPanel["ChatPanel<br/>onUserAction listener"]
    ActionQueue["actionQueueRef.current[]<br/>(action messages)"]
    ProcessQueue["processActionQueue()"]
    RunConversation["runConversation()"]
    
    AppWindow -->|User interaction| UserClick
    UserClick --> PostMessage
    PostMessage --> VibeContainer
    VibeContainer --> ChatPanel
    ChatPanel --> ActionQueue
    ActionQueue --> ProcessQueue
    ProcessQueue --> RunConversation
    
    ProcessQueue -->|Sequential processing| ProcessQueue
```

The listener at [apps/webuiapps/src/components/ChatPanel/index.tsx:552-580]() formats user actions as messages:

```
[User performed action in Diary (appName: diary)] action_type: VIEW, params: {"entry_id": "123"}
```

These messages are queued and processed sequentially to prevent race conditions, with each action triggering a full conversation cycle.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:521-580]()

---

## State Persistence

The ChatPanel implements debounced persistence for chat history, saving to both the filesystem (via `/api/session-data`) and localStorage as a cache.

### Persistence Mechanism

| State | Save Trigger | Destination | Debounce |
|-------|-------------|-------------|----------|
| `messages` | State change | `saveChatHistory(sessionPath, messages, chatHistory, suggestedReplies)` | 500ms |
| `chatHistory` | State change | Same as above | 500ms |
| `suggestedReplies` | State change | Same as above | 500ms |
| `config` | User saves settings | `saveConfig(config, imageGenConfig)` | Immediate |
| `charCollection` | User selects character | `saveCharacterCollection(collection)` | Immediate |
| `modCollection` | Target completion | `saveModCollection(collection)` | Immediate |

The debounce timer is managed at [apps/webuiapps/src/components/ChatPanel/index.tsx:358-372]():

```typescript
useEffect(() => {
  if (messages.length === 0 && chatHistory.length === 0) return;
  if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
  saveTimerRef.current = setTimeout(() => {
    saveChatHistory(sessionPathRef.current, messagesRef.current, chatHistoryRef.current, suggestedRepliesRef.current);
  }, 500);
  return () => {
    if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
  };
}, [messages, chatHistory, suggestedReplies]);
```

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:352-372]()

---

## Settings Modal

The `SettingsModal` component ([apps/webuiapps/src/components/ChatPanel/index.tsx:1115-1303]()) provides configuration for both LLM and image generation services.

### Configurable Parameters

**LLM Settings:**
- `provider`: `'openai' | 'anthropic' | 'deepseek' | 'minimax'`
- `apiKey`: API key for the selected provider
- `baseUrl`: API endpoint (defaults vary by provider)
- `model`: Model name (e.g., `"gpt-4o"`, `"claude-3-5-sonnet-20241022"`)
- `customHeaders`: Optional headers in `Key: Value` format (one per line)

**Image Generation Settings:**
- `provider`: `'openai' | 'gemini'`
- `apiKey`: API key
- `baseUrl`: API endpoint
- `model`: Model name (e.g., `"dall-e-3"`, `"gemini-2.0-flash-exp"`)
- `customHeaders`: Optional headers

When the user saves settings, both configurations are persisted via `saveConfig()` and `saveImageGenConfig()`, which write to `~/.openroom/config.json` and update localStorage cache.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1115-1303]()

---

## Session Reset and Clear Operations

The ChatPanel provides two distinct operations for managing conversation state:

### Clear Chat History

The `handleClearHistory` function ([apps/webuiapps/src/components/ChatPanel/index.tsx:451-454]()) removes all messages while preserving app data and memories. It then re-seeds the prologue from the active mod's configuration.

### Reset Session

The `handleResetSession` function ([apps/webuiapps/src/components/ChatPanel/index.tsx:456-500]()) performs a complete reset:

1. Calls `/api/session-reset?path={sessionPath}` to delete server-side session directory
2. Clears localStorage cache for the session
3. Resets all state: messages, chatHistory, suggestedReplies, memories, currentEmotion
4. Closes all open app windows via `closeAllWindows()`
5. Resets mod progress via `modManager.reset()`
6. Re-seeds prologue and opening suggested replies
7. Re-seeds meta files via `seedMetaFiles()`

This operation is destructive and cannot be undone—it returns the session to its initial state as if the user had never started the conversation.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:451-500]()

---

## Character and Mod Panel Integration

The ChatPanel renders two additional modal panels for managing characters and mods:

### CharacterPanel

Rendered when `showCharacterPanel` is true ([apps/webuiapps/src/components/ChatPanel/index.tsx:1082-1092]()), this panel allows:
- Viewing all available characters in the collection
- Switching the active character
- Editing character properties (name, prompt, emotions)

Clicking the character name in the header ([apps/webuiapps/src/components/ChatPanel/index.tsx:956-962]()) opens this panel.

### ModPanel

Rendered when `showModPanel` is true ([apps/webuiapps/src/components/ChatPanel/index.tsx:1094-1106]()), this panel allows:
- Viewing all available mods (storylines)
- Switching the active mod
- Viewing current stage progress and targets

Clicking the stage indicator ([apps/webuiapps/src/components/ChatPanel/index.tsx:964-966]()) opens this panel.

Both panels use a callback pattern: on save, they update their respective collections and persist changes to disk, then close the modal.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:1082-1106](), [apps/webuiapps/src/components/ChatPanel/index.tsx:956-966]()

---

## Extended DisplayMessage Structure

The ChatPanel uses an extended message type that includes character-specific fields:

```typescript
interface CharacterDisplayMessage extends DisplayMessage {
  emotion?: string;           // Character emotion for this message
  suggestedReplies?: string[]; // Up to 3 suggested user replies
  toolCalls?: string[];        // Collapsed summary of tool calls taken
}
```

This structure allows the UI to:
- Display appropriate character emotions (via video/image media)
- Show suggested reply buttons below the message
- Reveal tool execution details in a collapsible "Actions taken" section

The `toolCalls` array is populated from `pendingToolCallsRef.current` when `respond_to_user` is called ([apps/webuiapps/src/components/ChatPanel/index.tsx:698-706]()), capturing all intermediate tool executions that occurred during that conversation turn.

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:93-97](), [apps/webuiapps/src/components/ChatPanel/index.tsx:698-706]()

---

## Render Structure

The ChatPanel renders a two-column layout:

```mermaid
graph TB
    Panel["div.panel"]
    
    subgraph "Left Column"
        AvatarSide["div.avatarSide"]
        EmotionMedia["video or img<br/>(character emotion)"]
    end
    
    subgraph "Right Column"
        ChatSide["div.chatSide"]
        Header["Header<br/>(character name, stage, actions)"]
        MessagesArea["Messages area<br/>(chat bubbles)"]
        SuggestedRepliesArea["Suggested replies<br/>(buttons)"]
        InputArea["Input area<br/>(textarea + send button)"]
    end
    
    Panel --> AvatarSide
    Panel --> ChatSide
    AvatarSide --> EmotionMedia
    ChatSide --> Header
    ChatSide --> MessagesArea
    ChatSide --> SuggestedRepliesArea
    ChatSide --> InputArea
```

The avatar side ([apps/webuiapps/src/components/ChatPanel/index.tsx:921-950]()) displays the character's current emotion as video (with auto-play and loop control) or static image, using `resolveEmotionMedia()` to find the appropriate asset.

The chat side contains:
- **Header** ([apps/webuiapps/src/components/ChatPanel/index.tsx:954-998]()): Character name (clickable), stage indicator (clickable), reset/clear/settings buttons
- **Messages** ([apps/webuiapps/src/components/ChatPanel/index.tsx:1000-1031]()): Scrollable message list with role-based styling
- **Suggested Replies** ([apps/webuiapps/src/components/ChatPanel/index.tsx:1033-1042]()): Up to 3 buttons for quick responses
- **Input Area** ([apps/webuiapps/src/components/ChatPanel/index.tsx:1044-1063]()): Textarea with Enter-to-send and send button

**Sources:** [apps/webuiapps/src/components/ChatPanel/index.tsx:917-1065]()

---

