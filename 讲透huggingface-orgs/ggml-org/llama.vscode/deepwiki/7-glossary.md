<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vscode · page 7 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/help.md](resources/help.md)
- [src/constants.ts](src/constants.ts)
- [src/telegram-bot.ts](src/telegram-bot.ts)
- [src/types.ts](src/types.ts)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural concepts used within the `llama.vscode` extension.

## Core Concepts

### FIM (Fill-In-the-Middle)
A technique used for code completion where the model is provided with a "prefix" (code before the cursor) and a "suffix" (code after the cursor) to predict the missing code in between.
*   **Implementation**: Handled by `LlamaServer.getFimCompletion` [src/llama-server.ts:246-289]().
*   **Data Flow**: The `Completion` class captures the document state, retrieves surrounding lines using `Utils.getPrefixLines` and `Utils.getSuffixLines` [src/utils.ts:36-44](), and sends them to the llama.cpp server.

### RAG (Retrieval-Augmented Generation)
A method to improve LLM responses by retrieving relevant documents from a local index before generating text. In this extension, it is used to provide project-wide context to the Chat and Agent features.
*   **Implementation**: Managed by `ChatContext` [src/chat-context.ts:25-30]().
*   **Logic**: It involves file indexing, keyword filtering via BM25, and re-ranking using embeddings [src/chat-context.ts:133-170]().

### BM25 (Best Matching 25)
A ranking function used by the search engine to estimate the relevance of documents to a given search query. It is the first stage of the RAG pipeline.
*   **Implementation**: `Utils.computeBM25Stats` and `Utils.bm25Score` [src/utils.ts:59-125]().
*   **Role**: It filters the large codebase down to a manageable set of "candidate" chunks before expensive embedding comparisons occur [src/chat-context.ts:145-155]().

### Env (Environment)
A logical grouping of up to four different models (Completion, Chat, Embeddings, and Tools) and their associated settings.
*   **Data Structure**: Defined by the `Env` interface [src/types.ts:51-62]().
*   **Behavior**: Selecting an environment automatically starts the required `llama-server` processes for each model type assigned to that environment [src/application.ts:190-210]().

Sources: [src/constants.ts:2-7](), [src/types.ts:51-62](), [src/telegram-bot.ts:8-139]()

---

## Architectural Components

### Ring Buffer & ExtraContext
A fixed-size buffer that tracks recently visited or edited code snippets ("chunks") to provide immediate local context for FIM completions without requiring a full RAG search.
*   **Implementation**: The `ExtraContext` class [src/extra-context.ts:14-20]().
*   **Data Flow**: As the user edits files, `onDidSaveTextDocument` triggers `ExtraContext.add` [src/extra-context.ts:55-65](), which pushes new `ChunkEntry` objects into the buffer.

### LRU Cache
A "Least Recently Used" cache implemented in the completion system to store previous model outputs.
*   **Implementation**: Used within the `Completion` class to avoid redundant network requests for identical code states.
*   **Logic**: When a user types, the system first checks the cache for a matching prefix/suffix pair before calling `LlamaServer` [src/completion.ts:110-130]().

### KV Cache (Smart Context Reuse)
A feature of `llama.cpp` that allows the server to persist the internal state of processed tokens across requests.
*   **Usage**: Enabled via the `--cache-reuse` flag in model templates [src/constants.ts:74-79]().

### ChatContext
The subsystem responsible for managing the RAG pipeline, document chunking, indexing, BM25 filtering, and embedding re-ranking.
*   **Implementation**: Defined in `src/chat-context.ts` [src/chat-context.ts:25-30]().

Sources: [src/constants.ts:74-79](), [src/types.ts:34-42]()

---

## Agentic Systems & Tools

### Agent & Subagent
*   **Agent**: An autonomous entity defined by a system prompt, a specific tools model, and a set of allowed skills/tools [src/types.ts:64-71]().
*   **Subagent**: Delegated child agent tasks executed within the agent loop via tools like `delegate_task` to handle specialized scopes [src/types.ts:67-67]().

### Tools & MCP
*   **Tools**: Functions that the Llama Agent can execute to interact with the file system, terminal, or VS Code API [src/llama-agent.ts:450-500]().
*   **MCP (Model Context Protocol)**: A standard enabling the agent to use external tools provided by other installed VS Code extensions or MCP servers [src/llama-agent.ts:131-132]().

### Auto Memory
A persistent memory mechanism where the agent automatically stores important context across conversations in project-specific `.md` files under the workspace storage folder [resources/help.md:29-33]().

### Hooks
An event system allowing custom scripts to intercept lifecycle events such as `preToolUse`, `postToolUse`, `userPromptSubmit`, and `stop` [src/constants.ts:28-33](), [src/types.ts:141-145]().

### .lvs Script
A lightweight domain-specific language script format used for agent script commands (`.lvs` file suffix) to automate internal extension actions [resources/help.md:10-10](), [src/constants.ts:100-104]().

### AgentCommand & Skill
*   **AgentCommand**: Predefined prompt templates or scripts (stored in `agent_commands`) mapped to agent actions [resources/help.md:6-10](), [src/types.ts:73-80]().
*   **Skill**: Higher-level capability groupings logically tied to prompt commands [resources/help.md:7-7]().

Sources: [resources/help.md:1-41](), [src/constants.ts:28-33](), [src/types.ts:64-80]()

---

## Technical Definitions

### GGUF
The file format used by `llama.cpp` for storing quantized LLM weights. The extension specifically utilizes this format when downloading and configuring models from HuggingFace [src/constants.ts:74-86]().

### SSE (Server-Sent Events)
A web technology allowing the server to stream real-time token generation updates back to the extension client.
*   **Implementation**: Handled during chat and tool streaming responses where `stream: true` is configured [src/llama-server.ts:210-230]().

### Thought Filtering
The process of parsing and stripping internal "reasoning" or "chain-of-thought" blocks (e.g., ``) from model generation output before presenting it to the user.
*   **Implementation**: `LlamaServer.stripThoughts` [src/llama-server.ts:178-196]().

### Chunks
Small segments of code (typically 20-50 lines) extracted from documents, assigned hash identifiers and embeddings, and utilized in context retrieval [src/types.ts:34-42]().

### Persistence
The mechanism using VS Code storage (`vscode.Memento`) to save chats, agent state, and configurations across sessions [src/agent-service.ts:18-22]().

### ModelType
An enumeration defining the four primary model operational roles in the extension: `Completion`, `Chat`, `Embeddings`, and `Tools` [src/constants.ts:2-7]().

### UI_TEXT_KEYS
A centralized mapping dictionary of string constants used for internationalization, translations, and consistent UI element labeling across views [src/constants.ts:111-171]().

### Telegram Bot
A remote control integration service allowing authenticated users to prompt the agent, inspect models, check environment state, and receive execution notifications via Telegram [src/telegram-bot.ts:8-139]().

Sources: [src/constants.ts:2-7](), [src/types.ts:34-42](), [src/telegram-bot.ts:8-139]()

---

## System Diagrams

### Natural Language to Code Entity Mapping: Completion Workflow
This diagram bridges the user's intent (getting a code suggestion) to the specific classes and functions in the codebase.

```mermaid
graph TD
    User[""User Types Code""] -- "Trigger" --> Provider[""LlamaCompletionProvider""]
    Provider -- "calls" --> Comp[""Completion.getLlamaCompletion()""]
    
    subgraph ""Context Assembly""
        Comp -- "fetch prefix/suffix" --> Utils[""Utils.getPrefixLines / getSuffixLines""]
        Comp -- "fetch snippets" --> Extra[""ExtraContext.getChunks()""]
    end
    
    Comp -- "request" --> Server[""LlamaServer.getFimCompletion()""]
    Server -- "HTTP POST /infill" --> LlamaCpp[""llama.cpp Process""]
    
    LlamaCpp -- "JSON Response" --> Server
    Server -- "LlamaResponse" --> Comp
    Comp -- "InlineCompletionItem" --> User
```
Sources: [src/completion.ts:50-100](), [src/llama-server.ts:246-289](), [src/utils.ts:36-44](), [src/extra-context.ts:80-95]()

### Natural Language to Code Entity Mapping: Agent Tool Loop
This diagram maps agentic execution and tool invocation to code entities in `LlamaAgent` and `TelegramBot`.

```mermaid
graph TD
    UserInput[""User Prompt / Telegram Message""] -- "handle" --> Agent[""LlamaAgent.run()""]
    
    subgraph ""Execution & Tools Loop""
        Agent -- "get model response" --> Server[""LlamaServer.getToolsResponse()""]
        Server -- "tool calls" --> Agent
        Agent -- "dispatch tool" --> Tools[""Tools.execute()""]
        Tools -- "file / terminal action" --> VSCode[""VS Code API / FileSystem""]
        VSCode -- "result" --> Agent
    end
    
    Agent -- "store memory" --> AutoMem[""Auto Memory (.md)""]
    Agent -- "stream response" --> View[""AgentView.tsx / TelegramBot""]
```
Sources: [src/llama-agent.ts:165-168](), [src/llama-agent.ts:250-300](), [src/telegram-bot.ts:48-139](), [src/constants.ts:2-7]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ModelType** | Enum defining roles: `Completion`, `Chat`, `Embeddings`, `Tools`. | [src/constants.ts:2-7]() |
| **Persistence** | Mechanism using `vscode.Memento` to preserve state. | [src/agent-service.ts:18-22]() |
| **Chunks** | Small segments of code with embeddings used for context. | [src/types.ts:34-42]() |
| **AgentCommand** | Predefined prompts or scripts mapped to agent actions. | [src/types.ts:73-80]() |
| **ChatContext** | Subsystem responsible for RAG indexing and search. | [src/chat-context.ts:25-30]() |
| **Env** | Grouping of models and configuration settings. | [src/types.ts:51-62]() |
| **UI_TEXT_KEYS** | Centralized string dictionary for UI text and localization. | [src/constants.ts:111-171]() |

Sources: [src/constants.ts:2-7](), [src/constants.ts:111-171](), [src/types.ts:34-80](), [src/chat-context.ts:25-30]()