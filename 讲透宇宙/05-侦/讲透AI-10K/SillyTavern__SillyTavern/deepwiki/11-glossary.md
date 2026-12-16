<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/index.html](public/index.html)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/constants.js](public/scripts/constants.js)
- [public/scripts/extensions/caption/settings.html](public/scripts/extensions/caption/settings.html)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/openai.js](public/scripts/openai.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/tool-calling.js](public/scripts/tool-calling.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/backends/chat-completions.js](src/endpoints/backends/chat-completions.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/prompt-converters.js](src/prompt-converters.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>





This page provides definitions for codebase-specific terms, jargon, and abbreviations used within the SillyTavern project. It is intended to assist onboarding engineers in navigating the relationship between domain-specific concepts and their technical implementations.

## Core System Terms

### Character Card
The data structure representing an AI persona. It includes visual assets (avatars) and metadata (name, description, personality). SillyTavern primarily uses the **Spec V2** format for PNG metadata embedding.
*   **Implementation**: Parsed and managed via `public/scripts/utils.js` and server-side in `src/endpoints/characters.js`. The `DiskCache` class in `src/endpoints/characters.js` manages caching of character data.
*   **Code Pointers**:
    *   `[public/scripts/utils.js:157-157]()` (Character filename generation via `getCharaFilename`)
    *   `[public/script.js:333-354]()` (Character management function imports)
    *   `[src/endpoints/characters.js:38-159]()` (DiskCache class definition)
    *   `[src/endpoints/characters.js:176-200]()` (readCharacterData function utilizing DiskCache)
*   **Sources**: `[public/script.js:333-354]()`, `[public/scripts/utils.js:157-157]()`, `[src/endpoints/characters.js:38-200]()`

### World Info (Lorebook)
A system for dynamic context injection based on keyword triggers. It allows the AI to "remember" specific world details only when they are mentioned in the chat history or character definitions.
*   **Implementation**: Managed by `public/scripts/world-info.js`. It uses a scanning engine to check text against defined keywords.
*   **Key Logic**:
    *   `world_info_logic`: Defines activation rules like `AND_ANY`, `AND_ALL`, and `NOT_ANY` `[public/scripts/world-info.js:33-38]()`.
    *   `scan_state`: Tracks the state of the evaluation (Initial, Recursion, etc.) `[public/scripts/world-info.js:43-60]()`.
    *   `world_info_insertion_strategy`: Determines the order of global vs. character-specific entries `[public/scripts/world-info.js:27-31]()`.
*   **Sources**: `[public/scripts/world-info.js:1-100]()`

### Slash Commands
A system for executing client-side and server-side functions via a `/command` syntax in the chat input. Commands can be nested, piped, and used within macros.
*   **Implementation**: The `SlashCommandParser` handles the orchestration. Commands are registered using `SlashCommandParser.addCommand`.
*   **Code Pointers**:
    *   `[public/script.js:191-191]()` (Imports for slash command related functions)
    *   `[public/scripts/slash-commands.js:106-111]()` (Parser initialization and registration)
    *   `[public/scripts/slash-commands.js:141-171]()` (Mapping of API connection commands in `CONNECT_API_MAP`)
    *   `[public/scripts/slash-commands/SlashCommandParser.js:1-50]()` (The parser engine definition)
*   **Sources**: `[public/script.js:191-191]()`, `[public/scripts/slash-commands.js:1-171]()`

---

## Technical Mapping: Natural Language to Code Entities

### Generation Pipeline Mapping
This diagram bridges the gap between user-facing "Generation" and the internal code entities that handle the request.

```mermaid
graph TD
    User["User Interface (index.html)"] -- "Click Send" --> Script["public/script.js: Generate()"]
    Script -- "Chat Completion" --> OAI["public/scripts/openai.js: sendOpenAIRequest()"]
    Script -- "Text Completion" --> TGen["public/scripts/textgen-settings.js: generateTextGenWithStreaming()"]
    
    OAI -- "POST /api/backends/chat-completions" --> ServerOAI["src/endpoints/backends/chat-completions.js: sendClaudeRequest() / sendOpenAIRequest()"]
    TGen -- "POST /api/backends/text-completions" --> ServerTGen["src/endpoints/backends/text-completions.js"]
    
    ServerOAI -- "Adapter Pattern" --> Conv["src/prompt-converters.js: convertClaudeMessages()"]
    ServerOAI -- "SSE Stream" --> Client["public/scripts/sse-stream.js: getEventSourceStream()"]
```
**Sources**: `[public/script.js:104-104]()`, `[public/scripts/openai.js:91-92]()`, `[public/scripts/textgen-settings.js:30-30]()`, `[public/scripts/sse-stream.js:48-48]()`, `[src/endpoints/backends/chat-completions.js:213-213]()`

### Data Persistence Mapping
How user data moves from the browser to the local filesystem.

```mermaid
graph LR
    subgraph "Client_Space"
        UI["UI_Input"] --> PU["public/scripts/power-user.js: power_user"]
        PU --> SD["public/script.js: saveSettingsDebounced()"]
    end

    subgraph "Network"
        SD -- "AJAX_POST_/api/settings/save" --> Route["server.js"]
    end

    subgraph "Server_Space"
        Route["server.js"] -- "express.Router()" --> SM["src/endpoints/settings.js"]
        SM -- "fs.writeFile()" --> File["/data/default-user/settings.json"]
    end
```
**Sources**: `[public/scripts/power-user.js:116-116]()`, `[public/script.js:79-79]()`, `[src/endpoints/settings.js:1-18]()`

---

## AI & Generation Jargon

### Context Template / Story String
A template that defines how the prompt is structured before being sent to the LLM. It typically includes variables like `{{description}}`, `{{personality}}`, and `{{chat}}`.
*   **Default Implementation**: `[public/scripts/power-user.js:90-90]()` defines the `defaultStoryString`.
*   **Macro Engine**: The `MacroEngine` and `MacroParser` handle the replacement of these variables within the string.
*   **Code Pointers**:
    *   `[public/scripts/power-user.js:88-88]()` (renderStoryString function)
*   **Sources**: `[public/scripts/power-user.js:88-90]()`

### Samplers and Presets
Parameters that control the randomness and creativity of the LLM (e.g., Temperature, Top-P, Typical-P).
*   **Management**: Handled via `PresetManager` and specific provider scripts.
*   **Code Pointers**:
    *   `[public/scripts/openai.js:138-140]()` (Max temperature constants for various providers)
    *   `[public/scripts/openai.js:175-202]()` (Definition of `chat_completion_sources` mapping)
    *   `[public/scripts/textgen-settings.js:35-36]()` (Initialization of text generation parameters)
    *   `[public/index.html:91-111]()` (UI elements for Kobold Presets)
*   **Sources**: `[public/scripts/openai.js:138-140]()`, `[public/scripts/openai.js:175-202]()`, `[public/scripts/textgen-settings.js:35-36]()`, `[public/index.html:91-111]()`

### Tokenizers
Engines used to count how many "tokens" a piece of text consumes. SillyTavern supports multiple tokenizers (Tiktoken, SentencePiece, Llama3) to match different model requirements.
*   **Implementation**: `public/scripts/tokenizers.js` (Client-side) and `src/endpoints/tokenizers.js` (Server-side).
*   **Key Function**: `getTokenCountAsync` is the primary entry point for counting tokens `[public/scripts/tokenizers.js:234-234]()`.
*   **Code Pointers**:
    *   `[public/scripts/openai.js:71-71]()` (Import of `countTokensOpenAIAsync` and `getTokenizerModel`)
    *   `[src/endpoints/backends/chat-completions.js:61-68]()` (Server-side tokenizer imports)
*   **Sources**: `[public/scripts/tokenizers.js:234-234]()`, `[public/scripts/openai.js:71-71]()`, `[src/endpoints/backends/chat-completions.js:61-68]()`

### Prompt Manager
A centralized system for managing various prompt components (Main Prompt, NSFW Prompt, Jailbreak) and their injection order/depth.
*   **Implementation**: `public/scripts/PromptManager.js`.
*   **Key Classes**: 
    *   `Prompt`: Represents an individual prompt entity.
    *   `PromptManager`: Orchestrates the assembly of messages for chat completion `[public/scripts/openai.js:41-43]()`.
*   **Logic**: `setupChatCompletionPromptManager` initializes the pipeline for OpenAI-compatible requests `[public/scripts/openai.js:91-91]()`.
*   **Code Pointers**:
    *   `[public/script.js:220-220]()` (Import of `registerPromptManagerMigration`)
*   **Sources**: `[public/scripts/PromptManager.js:1-50]()`, `[public/scripts/openai.js:41-43]()`, `[public/scripts/openai.js:91-91]()`, `[public/script.js:220-220]()`

---

## UI & Interaction Terms

### Power User Settings
A global object containing advanced configuration for UI behavior, formatting, and experimental features.
*   **Implementation**: `public/scripts/power-user.js`.
*   **Key Variable**: `export const power_user = { ... }` `[public/scripts/power-user.js:116-237]()`.
*   **Code Pointers**:
    *   `[public/script.js:82-82]()` (Import of `power_user`)
    *   `[public/style.css:70-89]()` (CSS variables referencing `SmartTheme` properties, which can be influenced by power user settings)
*   **Sources**: `[public/scripts/power-user.js:116-237]()`, `[public/script.js:82-82]()`, `[public/style.css:70-89]()`

### Extensions
Modular add-ons that provide extra functionality (e.g., Stable Diffusion, TTS, Expressions).
*   **Architecture**: Extensions are initialized via `initExtensions` in `public/scripts/extensions.js` `[public/script.js:190-190]()`.
*   **Context API**: Extensions interact with the core via `getContext()` `[public/scripts/extensions.js:5-5]()`.
*   **Code Pointers**:
    *   `[public/scripts/extensions/caption/settings.html:1-15]()` (Example of an extension's settings UI)
*   **Sources**: `[public/script.js:190-190]()`, `[public/scripts/extensions.js:5-5]()`, `[public/scripts/extensions/caption/settings.html:1-15]()`

### Personas
User-defined identities that represent the "human" side of the conversation.
*   **Implementation**: `public/scripts/personas.js`.
*   **Key Logic**: `initPersonas` and `setPersonaDescription` are used for identity management `[public/script.js:240-241]()`.
*   **Code Pointers**:
    *   `[public/scripts/world-info.js:26-26]()` (Import of persona-related functions)
    *   `[public/scripts/power-user.js:71-71]()` (Import of `persona_description_positions`)
*   **Sources**: `[public/script.js:240-241]()`, `[public/scripts/world-info.js:26-26]()`, `[public/scripts/power-user.js:71-71]()`

---

## System Abbreviations

| Abbreviation | Full Term | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **OAI** | OpenAI | Refers to OpenAI-compatible APIs (Claude, Mistral, etc.). | `public/scripts/openai.js` |
| **NAI** | NovelAI | A specific text generation provider. | `public/scripts/nai-settings.js` |
| **KAI** | KoboldAI | A popular local/distributed backend. | `public/scripts/kai-settings.js` |
| **SSE** | Server-Sent Events | Technology used for streaming responses. | `public/scripts/sse-stream.js` |
| **WI** | World Info | Contextual lore injection system. | `public/scripts/world-info.js` |
| **AN** | Author's Note | A short prompt injected at a specific depth. | `public/scripts/authors-note.js` |
| **QR** | Quick Reply | Executable buttons for chat automation. | `public/script.js:191-191` |
| **RAG** | Retrieval-Augmented Gen | Vector storage and retrieval system. | `public/scripts/extensions/vectors/index.js` |

**Sources**: `[public/scripts/openai.js:175-202]()`, `[public/scripts/world-info.js:27-31]()`, `[public/scripts/authors-note.js:219-219]()`, `[public/scripts/openai.js:48-48]()`, `[public/scripts/kai-settings.js:17-25]()`