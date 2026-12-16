<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 6 AI Integration · fetched 2026-11-19 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CHAT2DB_AI_SQL.md](CHAT2DB_AI_SQL.md)
- [Chat2DB_LICENSE](Chat2DB_LICENSE)
- [LICENSE](LICENSE)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/AbstractParser.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/AbstractParser.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/PdfParse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/PdfParse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatOpenAiApi.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatOpenAiApi.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbedding.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbedding.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbeddingResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbeddingResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/model/EsTableSchema.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/model/EsTableSchema.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/EsTableSchemaRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/EsTableSchemaRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/TableSchemaRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/TableSchemaRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/EsTableSchemaResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/EsTableSchemaResponse.java)

</details>



Chat2DB integrates advanced Artificial Intelligence capabilities directly into the database management workflow. By leveraging Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG), Chat2DB provides features such as Natural Language to SQL (NL2SQL), SQL explanation, optimization, and cross-dialect conversion.

The system is designed with a multi-provider architecture, allowing users to connect to various AI backends including OpenAI, Azure OpenAI, Claude, and several domestic Chinese LLMs like Baichuan and Tongyi Qianwen.

## Core Capabilities

The AI features are categorized by `PromptType`, which defines the instructions sent to the underlying model [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java:15-41]().

| Feature | Description |
| :--- | :--- |
| **NL2SQL** | Converts natural language descriptions into executable SQL queries. |
| **SQL Explain** | Translates complex SQL code into human-readable explanations. |
| **SQL Optimizer** | Analyzes SQL queries and provides performance optimization suggestions. |
| **SQL Conversion** | Converts SQL dialects (e.g., MySQL to Oracle) to simplify migrations. |
| **Text Generation** | General purpose chat and prompt-based text generation. |

## AI Architecture Overview

The AI subsystem bridges the gap between the user's natural language input and the technical database schema. It utilizes a streaming pipeline to provide real-time feedback to the frontend.

### From Natural Language to Code Entities

The following diagram illustrates how user requests flow through the backend controllers and are augmented with database metadata before reaching the AI providers.

**AI Request Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input (Natural Language)"]
        ChatReq["ChatRequest / ChatQueryRequest"]
    end

    subgraph "Backend Processing (Code Entity Space)"
        CC["ChatController"]
        TGC["TextGenerationController"]
        PC["Prompt Construction (buildPrompt)"]
        DS["distributeAISql (Strategy Selector)"]
    end

    subgraph "Metadata & Context"
        TS["TableService (Schema Extraction)"]
        GCS["GatewayClientService (RAG Search)"]
    end

    User --> CC
    CC --> TGC
    TGC --> PC
    PC --> TS
    PC --> GCS
    PC --> DS
    
    DS --> OpenAI["OpenAIClient"]
    DS --> Azure["AzureOpenAIClient"]
    DS --> Chat2DB["Chat2dbAIClient"]
```
**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:91-131](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java:26-90]()

## Subsystem Overviews

### AI Backend & Providers
The backend is centered around `ChatController`, which manages Server-Sent Events (SSE) for streaming AI responses [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:142-169](). It uses a distribution strategy to route requests to the configured provider client (e.g., `OpenAIClient`, `ClaudeAIClient`, `ZhipuChatAIClient`).

For details, see [AI Backend: ChatController & Provider Clients](#6.1).

### RAG & Schema Embeddings
To improve NL2SQL accuracy, Chat2DB uses RAG (Retrieval-Augmented Generation). The `EmbeddingController` manages the ingestion of database schemas into vector stores like Milvus or Elasticsearch [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:87-154](). When a user asks a question, the system searches for relevant table DDLs to provide context to the LLM.

**Schema Ingestion & Retrieval**
```mermaid
graph LR
    subgraph "Database Entities"
        DB[("Target Database")]
        Tables["Table Metadata"]
    end

    subgraph "Embedding Pipeline"
        EC["EmbeddingController"]
        TS["TableService.pageQuery()"]
        GCS["GatewayClientService"]
    end

    subgraph "Vector Storage"
        Milvus["Milvus (Vector Store)"]
        ES["Elasticsearch (Schema Store)"]
    end

    DB --> Tables
    Tables --> TS
    TS --> EC
    EC --> GCS
    GCS --> Milvus
    GCS --> ES
```
**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:95-121](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:121-147]()

For details, see [RAG: Schema Embeddings & Knowledge Base](#6.2).

### AI Configuration
Users can configure their AI settings through the frontend UI, which communicates with the `AiConfigController`. This includes setting API keys, proxy hosts, and selecting the active `AIType`. The `GatewayClientService` acts as a proxy for Chat2DB's proprietary AI service and centralized vector management [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:25-42]().

For details, see [AI Configuration (Frontend & Backend)](#6.3).

---

