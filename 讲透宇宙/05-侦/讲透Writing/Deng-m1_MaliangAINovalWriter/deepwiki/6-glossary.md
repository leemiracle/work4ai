<!-- source: DeepWiki mcp.deepwiki.com · repo Deng-m1/MaliangAINovalWriter · page 6 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .cursor/rules/backend_structure.mdc
- .cursor/rules/frontbackapiguide.mdc
- .cursor/rules/frontend_structure.mdc
- .cursor/rules/gloalrule.mdc

</details>



This glossary defines the specific terminology, architectural patterns, and domain-specific concepts used throughout the MaliangAINovalWriter codebase. It serves as a reference for onboarding engineers to understand the relationship between the natural language domain of creative writing and the technical implementation in Flutter and Spring Boot.

## 1. Novel Hierarchy Terms

The system follows a strict hierarchical structure for organizing literary content. This hierarchy is enforced in both the database schema and the frontend state management.

| Term | Definition | Code Entity (Backend) | Code Entity (Frontend) |
| :--- | :--- | :--- | :--- |
| **Novel** | The top-level container representing a complete book project. | `Novel.java` | `Novel` model |
| **Act** | A major structural division within a novel (e.g., "Volume 1" or "The Beginning"). | `Act.java` | `Act` model |
| **Chapter** | A subdivision of an Act, containing multiple scenes. | `Chapter.java` | `Chapter` model |
| **Scene** | The smallest unit of narrative content where the actual writing occurs. | `Scene.java` | `Scene` model |
| **Scene Content** | The actual text of a scene, managed separately for versioning. | `SceneContent.java` | `SceneContent` model |

### Natural Language to Code Mapping: Novel Structure
The following diagram illustrates how literary concepts map to specific classes and the data flow between them.

**Diagram: Structural Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Literary Concepts)"
        Book["Book/Story"]
        Volume["Volume/Part"]
        Chap["Chapter"]
        StorySegment["Scene/Beat"]
    end

    subgraph "Code Entity Space (Technical Implementation)"
        N["Novel.java [domain/Novel.java]"]
        A["Act.java [domain/Act.java]"]
        C["Chapter.java [domain/Chapter.java]"]
        S["Scene.java [domain/Scene.java]"]
        SC["SceneContent.java [domain/SceneContent.java]"]
    end

    Book --> N
    Volume --> A
    Chap --> C
    StorySegment --> S
    S -- "owns" --> SC

    N -- "1:N" --> A
    A -- "1:N" --> C
    C -- "1:N" --> S
```
**Sources:** [AINovalServer/src/main/java/com/ainovel/server/domain/Novel.java:1-30](), [.cursor/rules/gloalrule.mdc:27-28]()

---

## 2. AI & Machine Learning Concepts

The platform utilizes specific AI patterns for creative assistance, primarily focused on Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG).

*   **Universal AI**: A unified interface for interacting with different LLM providers (OpenAI, DeepSeek, Gemini, etc.) without coupling business logic to specific APIs.
    *   **Implementation**: `UniversalAIService` and `AbstractAIModelProvider`.
*   **RAG (Retrieval-Augmented Generation)**: A technique used in the "Codex" to provide the AI with context from the novel's world-building notes.
    *   **Implementation**: `NovelRagAssistant.java` uses `ChromaVectorStore` to fetch relevant `KnowledgeChunk` entities.
*   **Next Outline (剧情推演)**: A specialized feature that uses AI to predict or suggest the next sequence of plot points based on current context.
    *   **Implementation**: `NextOutlineService.java` and `NextOutlineScreen.dart`.
*   **Memory Mode (记忆模式)**: A chat configuration that allows the AI to "remember" previous plot points or character details during a session.
    *   **Implementation**: `ChatMemoryConfigDto.java` and `AIChatController.java`.

### Natural Language to Code Mapping: AI Interaction
**Diagram: AI Feature Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        PlotDeduction["'What happens next?'"]
        WorldConsistency["'Check my lore'"]
        Streaming["'Typewriter effect'"]
    end

    subgraph "Code Entity Space"
        NOS["NextOutlineService.java [service/NextOutlineService.java]"]
        RAG["NovelRagAssistant.java [service/rag/NovelRagAssistant.java]"]
        SSE["SseClient.dart [services/sse_client.dart]"]
        UAI["UniversalAIService.java [service/ai/UniversalAIService.java]"]
    end

    PlotDeduction --> NOS
    WorldConsistency --> RAG
    Streaming --> SSE
    NOS --> UAI
    RAG --> UAI
```
**Sources:** [.cursor/rules/frontbackapiguide.mdc:109-119](), [AINovalServer/src/main/java/com/ainovel/server/service/ai/UniversalAIService.java:1-50]()

---

## 3. Architectural Patterns & Jargon

*   **BLoC (Business Logic Component)**: The primary state management pattern used in the Flutter frontend. It separates UI from business logic using Streams.
    *   **Key Files**: Located in `lib/blocs/` (e.g., `EditorBloc`, `NovelListBloc`).
*   **SSE (Server-Sent Events)**: The protocol used for streaming AI responses to the frontend to create a "typewriter" effect.
    *   **Implementation**: Backend uses `Flux<ServerSentEvent<T>>` in controllers; Frontend uses `SseClient`.
*   **Codex (知识库)**: The system-wide name for the Knowledge Base where users store world-building details, character bios, and setting information.
*   **Plan View**: A visualization mode in the frontend that shows the novel's structure (Acts/Chapters) in a bird's-eye view.
*   **NovelId Isolation**: A security and data integrity pattern where almost all API requests must include a `novelId` to ensure the user is accessing data within the correct project context.

**Sources:** [.cursor/rules/frontend_structure.mdc:12-19](), [.cursor/rules/frontbackapiguide.mdc:41-71](), [.cursor/rules/frontbackapiguide.mdc:172-175]()

---

## 4. Chinese-Language Domain Terms

Since the primary target audience and developers are Chinese-speaking, several terms in the UI and documentation map to specific code concepts:

| Chinese Term | English Translation | Code Reference |
| :--- | :--- | :--- |
| **剧情推演** | Plot Deduction / Next Outline | `NextOutlineService` |
| **知识库 / 世界观** | Knowledge Base / Codex | `KnowledgeService` |
| **灵感对话** | Inspiration Chat / AI Chat | `AIChatController` |
| **大纲** | Outline | `Novel.outline` |
| **正文** | Main Text / Content | `SceneContent.content` |
| **分卷** | Volume / Act | `Act` |

**Sources:** [.cursor/rules/gloalrule.mdc:52-56](), [.cursor/rules/frontbackapiguide.mdc:109-113]()

---

## 5. Key Class & File References

### Backend (Spring Boot)
*   **`AiNovelServerApplication`**: The main entry point for the backend service. [[AINovalServer/src/main/java/com/ainovel/server/AiNovelServerApplication.java:1-15]]()
*   **`application.yml`**: The central configuration file for database connections, AI API keys, and server settings. [[AINovalServer/src/main/resources/application.yml:1-50]]()
*   **`SecurityConfig`**: Defines JWT authentication and endpoint permissions. [[AINovalServer/src/main/java/com/ainovel/server/config/SecurityConfig.java:1-40]]()

### Frontend (Flutter)
*   **`AppConfig`**: Holds global configuration like `apiBaseUrl`. [[AINoval/lib/config/app_config.dart:1-20]]()
*   **`ApiClient`**: The base wrapper for all HTTP communications, handling JWT headers and error interception. [[AINoval/lib/services/api_client.dart:1-100]]()
*   **`EditorScreen`**: The complex widget responsible for the main writing interface. [[AINoval/lib/screens/editor/editor_screen.dart:1-50]]()

**Sources:** [.cursor/rules/backend_structure.mdc:8-21](), [.cursor/rules/frontend_structure.mdc:8-19]()