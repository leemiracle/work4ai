<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 6 Context and Memory Systems · fetched 2026-11-19 -->

# Context and Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)

</details>



This page provides a high-level overview of SillyTavern's context and memory management systems. These systems augment AI prompts with additional information to improve response quality and consistency, bypassing the limitations of finite model context windows.

Three main subsystems work together to provide different types of context:
- **World Info System**: Keyword-triggered lore injection (detailed in [World Info System](#6.1)).
- **Chat Summarization**: Periodic conversation summaries (detailed in [Chat Summarization Extension](#6.2)).
- **Vector Storage/RAG**: Semantic retrieval of relevant information (detailed in [Vector Storage and RAG System](#6.3)).

## Purpose in the Generation Pipeline

Context and memory systems intelligently select and inject the most relevant information into each generation request via the `PromptManager` and extension hooks. They transform static character data and dynamic chat history into a structured prompt payload.

**Context Systems in Generation Pipeline**

```mermaid
graph TD
    UserMsg["User sends message"]
    Generate["Generate() called"]
    PromptMgr["setupChatCompletionPromptManager()"]
    
    subgraph ContextSystems["Context & Memory Systems"]
        WI["World Info System<br/>getWorldInfoPrompt()"]
        Memory["Memory Extension<br/>Module: '1_memory'"]
        Vectors["Vectors Extension<br/>'vectors'"]
    end
    
    subgraph PromptAssembly["Prompt Assembly"]
        ExtPrompts["extension_prompts object<br/>Keyed by position & identifier"]
        BuildPrompt["Build messages array"]
        InjectWI["Inject WI at scan depth"]
        InjectExt["Inject extension prompts<br/>at configured positions"]
    end
    
    API["sendOpenAIRequest()<br/>or text completion"]
    
    UserMsg --> Generate
    Generate --> PromptMgr
    PromptMgr --> WI
    PromptMgr --> Memory
    PromptMgr --> Vectors
    
    WI --> ExtPrompts
    Memory --> ExtPrompts
    Vectors --> ExtPrompts
    
    ExtPrompts --> BuildPrompt
    BuildPrompt --> InjectWI
    BuildPrompt --> InjectExt
    InjectExt --> API
```
Sources: [public/scripts/world-info.js:40-60](), [public/script.js:102-104]()

## System Architecture Overview

Each context system operates independently but coordinates through the extension prompt mechanism. They run at different stages of the generation process and inject content at configurable positions like `IN_PROMPT`, `BEFORE_PROMPT`, or `AT_DEPTH`.

**Context Systems Architecture**

```mermaid
graph TB
    subgraph WorldInfo["World Info System"]
        WIEntries["World Info Entries<br/>world_info object"]
        WIScanner["scan_state<br/>Keyword scanning"]
        WIActivation["world_info_logic<br/>AND/OR/NOT"]
        WIBudget["world_info_budget<br/>Token Budget Manager"]
    end
    
    subgraph MemoryExt["Memory Extension"]
        ChatHistory["Chat Messages<br/>chat array"]
        Summarizer["summarizeChat()<br/>Calls LLM Provider"]
        SummaryPrompt["Extension Prompt<br/>MODULE_NAME: '1_memory'"]
    end
    
    subgraph VectorExt["Vector/RAG Extension"]
        VecIndex["Vectra Index<br/>vectra library"]
        Embeddings["getVector()<br/>OpenAI, Transformers, etc."]
        VecPrompt["Extension Prompts<br/>'3_vectors'"]
    end
    
    subgraph Storage["Data Storage"]
        WIFiles["World Info Books<br/>world_names"]
        ChatFiles["Chat Persistence<br/>JSONL format"]
        Metadata["chat_metadata"]
    end
    
    WIFiles --> WIEntries
    ChatFiles --> ChatHistory
    
    WIEntries --> WIScanner
    WIScanner --> WIActivation
    WIActivation --> WIBudget
    
    ChatHistory --> Summarizer
    Summarizer --> SummaryPrompt
    
    ChatHistory --> Embeddings
    Embeddings --> VecIndex
    VecIndex --> VecPrompt
    
    Metadata -.stores.-> SummaryPrompt
```
Sources: [public/scripts/world-info.js:27-82](), [public/script.js:39-52]()

## World Info System Overview

The World Info system (Lorebooks) provides keyword-activated lore injection. When specific keywords appear in the chat or character descriptions, corresponding entries are inserted into the prompt based on the `world_info_insertion_strategy` [public/scripts/world-info.js:27-31]().

### Key Components
- **Scanning Logic**: Evaluates chat history based on `world_info_depth` [public/scripts/world-info.js:69]() and triggers based on `scan_state` [public/scripts/world-info.js:43-60]().
- **Activation Logic**: Supports complex triggers including `AND_ANY`, `NOT_ALL`, `NOT_ANY`, and `AND_ALL` [public/scripts/world-info.js:33-38]().
- **Budgeting**: Token-based limits controlled by `world_info_budget` [public/scripts/world-info.js:73]() and `world_info_budget_cap` [public/scripts/world-info.js:81]().

**Detailed architecture and behavior is documented in [World Info System](#6.1).**

## Chat Summarization Extension

The Memory extension (`1_memory`) periodically generates summaries of the conversation to preserve important context while staying within token limits. It utilizes `extension_prompt_roles` and `extension_prompt_types` to inject the summary into the prompt assembly pipeline.

### Key Components
- **Source Selection**: Can use the main LLM, Extras, or WebLLM for summarization.
- **Prompt Builders**: Supports `DEFAULT`, `RAW_BLOCKING`, and `RAW_NON_BLOCKING` strategies.
- **Injection**: Adds summary to prompt via `setExtensionPrompt` using the identifier `1_memory`.

**Detailed configuration and behavior is documented in [Chat Summarization Extension](#6.2).**

## Vector Storage and RAG System

The Vectors extension provides semantic retrieval (Retrieval-Augmented Generation) from long-term chat history, external files (Data Bank), or World Info entries.

### Key Components
- **Vectorization Sources**: Supports a wide array of embedding providers including OpenAI, Ollama, Cohere, and local Transformers.
- **Similarity Search**: Performs semantic queries using the current chat context to find relevant "chunks" of text.
- **Data Bank Integration**: Allows vectorizing external documents to provide factual context to the AI.

**Detailed architecture and configuration is documented in [Vector Storage and RAG System](#6.3).**

## Integration with Prompt Assembly

All context systems inject content through the extension prompt mechanism. This provides a unified interface for adding context at specific positions in the prompt, managed by the `PromptManager`.

**Extension Prompt Integration**

```mermaid
graph LR
    subgraph ExtensionPrompts["extension_prompts Object"]
        direction TB
        InPrompt["IN_PROMPT"]
        BeforePrompt["BEFORE_PROMPT"]
        AfterPrompt["AFTER_PROMPT"]
        AtDepth["AT_DEPTH"]
    end
    
    subgraph Systems["Context Systems"]
        WI["World Info<br/>world_info.js"]
        Mem["Memory Extension<br/>'1_memory'"]
        Vec["Vectors Extension<br/>'3_vectors'"]
    end
    
    subgraph Assembly["Prompt Assembly"]
        Builder["setupChatCompletionPromptManager()"]
        Final["Final Prompt Payload"]
    end
    
    WI --> InPrompt
    Mem --> InPrompt
    Vec --> AtDepth
    
    InPrompt --> Builder
    BeforePrompt --> Builder
    AfterPrompt --> Builder
    AtDepth --> Builder
    
    Builder --> Final
```
Sources: [public/script.js:102-104](), [public/scripts/world-info.js:27-31](), [public/scripts/power-user.js:83-90]()

---

This overview covers the integration and coordination of SillyTavern's context and memory systems. For detailed information about each subsystem's internal architecture, configuration options, and advanced features, see the dedicated pages:

- [World Info System](#6.1) - Keyword-based lore injection.
- [Chat Summarization Extension](#6.2) - Conversation summarization.
- [Vector Storage and RAG System](#6.3) - Semantic retrieval.

---

