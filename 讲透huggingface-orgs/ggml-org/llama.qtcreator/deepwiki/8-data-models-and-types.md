<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 8 Data Models and Types · fetched 2026-11-18 -->

# Data Models and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamachatmanager.h](llamachatmanager.h)
- [llamaconversationsview.cpp](llamaconversationsview.cpp)
- [llamastorage.cpp](llamastorage.cpp)
- [llamastorage.h](llamastorage.h)
- [llamathinkingsectionparser.cpp](llamathinkingsectionparser.cpp)
- [llamathinkingsectionparser.h](llamathinkingsectionparser.h)
- [llamatypes.h](llamatypes.h)

</details>



This page serves as a technical reference for the core data structures and models used within the `llama.qtcreator` plugin. These types facilitate communication between the UI, the SQLite storage layer, and the `llama.cpp` server.

## Overview of Core Types

The plugin relies on a set of C++ structures defined primarily in `llamatypes.h` to represent chat entities and server state.

### Messaging and Conversation Entities
*   **`Message`**: Represents a single turn in a conversation (user, assistant, tool, or system) [llamatypes.h:58-74]().
*   **`Conversation`**: Metadata for a chat session, including its unique ID and the current active branch pointer [llamatypes.h:113-119]().
*   **`ViewingChat`**: A convenience container pairing a `Conversation` with its filtered list of `Message` objects for UI display [llamatypes.h:121-125]().

### Server and Performance Metadata
*   **`LlamaCppServerProps`**: Contains hardware and model capabilities retrieved from the server, such as context size and multi-modal support (vision/audio) [llamatypes.h:127-138]().
*   **`TimingReport`**: Detailed performance metrics (tokens per second, prompt processing time) returned by the LLM [llamatypes.h:12-18]().
*   **`PromptProgress`**: Real-time status of the prompt ingestion, including cache hits and processed token counts [llamatypes.h:20-26]().

### System Entity Mapping
The following diagram bridges the conceptual "Chat Space" to the specific "Code Entities" that implement them.

**Diagram: Chat Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chat Session"]
        B["Chat History"]
        C["Attachments"]
        D["AI Performance"]
    end

    subgraph "Code Entity Space"
        A --> E["LlamaCpp::Conversation"]
        B --> F["LlamaCpp::Message"]
        C --> G["LlamaCpp::MessageExtra"]
        D --> H["LlamaCpp::TimingReport"]
        
        E -- "tracks" --> I["currNode (leafId)"]
        F -- "stored in" --> J["llamacpp.db (SQLite)"]
        G -- "serialized to" --> K["normalizeMsgsForAPI()"]
    end
```
**Sources:** [llamatypes.h:58-138](), [llamachatmanager.h:99-99](), [llamastorage.cpp:84-106]()

---

## Conversation Tree Model

The plugin uses a node-based branching structure for conversations. Instead of a flat list, messages are stored as nodes in a tree where each `Message` contains a `parent` ID and a list of `children` IDs [llamatypes.h:71-72](). This allows users to "branch" a conversation by editing an earlier message, creating a new path without deleting the original history.

The `Conversation` struct maintains a `currNode` field [llamatypes.h:117](), which points to the "leaf" of the currently active branch. When the UI renders a chat, `ChatManager` uses the `filterByLeafNodeId` algorithm to traverse the tree from that leaf back to the root, reconstructing the linear history for that specific branch [llamachatmanager.h:30-32]().

For details on tree traversal and sibling navigation, see **[Conversation Tree Model (#8.1)]()**.

**Sources:** [llamatypes.h:28-56](), [llamastorage.h:27-29]()

---

## Message Extras and Attachments

The `Message` struct includes a `QList<QVariantMap> extra` field [llamatypes.h:68](). This is a flexible variant system used to store multi-modal data and external context without bloating the primary `content` string.

### Supported Extra Types
| Type | Purpose | Key Fields |
| :--- | :--- | :--- |
| `textFile` | Raw text from attached project files | `name`, `content` |
| `imageFile` | Base64 encoded images for vision models | `name`, `base64Url` |
| `audioFile` | Base64 encoded audio for transcription/speech | `name`, `base64Data`, `mimeType` |
| `context` | External metadata (e.g., compiler errors) | `name`, `content` |

These extras are serialized into JSON for storage in the `messages` table [llamastorage.cpp:18-24]() and are transformed into the appropriate API payload format (e.g., `image_url` objects) by `ChatManager::normalizeMsgsForAPI` [llamachatmanager.h:99-99]().

For details on multi-modal handling, see **[Message Extras and Multi-modal Attachments (#8.2)]()**.

**Sources:** [llamatypes.h:76-103](), [llamastorage.cpp:26-37]()

---

## Thinking Section Parser

To support models that output internal reasoning (like DeepSeek-R1 or OpenAI o1), the plugin includes a `ThinkingSectionParser`. This utility identifies `` tokens within a message's stream [llamathinkingsectionparser.h:12-13]().

The parser extracts this content and wraps it in a collapsible HTML `<details>` block for the UI [llamathinkingsectionparser.cpp:58-60]().

**Diagram: Streaming Thought Processing**
```mermaid
graph LR
    subgraph "Stream Processing"
        direction LR
        A["Raw SSE Chunk"] --> B["ChatManager"]
        B --> C["ThinkingSectionParser::hasThinkingSection"]
        C -- "True" --> D["formatThinkingHtml"]
        D --> E["MarkdownLabel (UI)"]
    end
    
    subgraph "States"
        D -- "In Progress" --> F["'Thinking' + Spinner"]
        D -- "Completed" --> G["'Thought Process' + Icon"]
    end
```
**Sources:** [llamathinkingsectionparser.cpp:19-60](), [llamathinkingsectionparser.h:16-21]()

---

## Data Persistence (SQLite)

The `Storage` class handles the mapping between C++ structures and the `llamacpp.db` SQLite database [llamastorage.cpp:84-87]().

### Table Schema Overview
*   **`conversations`**: `id` (PK), `lastModified`, `currNode`, `name` [llamastorage.cpp:93-94]().
*   **`messages`**: `id` (PK), `convId` (FK), `type`, `timestamp`, `role`, `content`, `timings` (JSON), `extra` (JSON), `parent`, `children` (JSON) [llamastorage.cpp:97-106]().

The `Storage` singleton provides CRUD operations, including `deleteMessageBranch`, which recursively removes a node and all its descendants to maintain database integrity [llamastorage.h:32-32]().

**Sources:** [llamastorage.cpp:73-112](), [llamastorage.h:12-44]()

---

