<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 9 AI Integration System · fetched 2026-11-17 -->

# AI Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-module-ai/pom.xml](yudao-module-ai/pom.xml)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/AiChatMessageController.http](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/AiChatMessageController.http)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/vo/message/AiChatMessageRespVO.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/vo/message/AiChatMessageRespVO.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/vo/message/AiChatMessageSendReqVO.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/vo/message/AiChatMessageSendReqVO.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/vo/message/AiChatMessageSendRespVO.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/controller/admin/chat/vo/message/AiChatMessageSendRespVO.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/chat/AiChatMessageDO.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/chat/AiChatMessageDO.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/model/AiApiKeyDO.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/model/AiApiKeyDO.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/mysql/knowledge/AiKnowledgeSegmentMapper.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/mysql/knowledge/AiKnowledgeSegmentMapper.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/enums/model/AiPlatformEnum.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/enums/model/AiPlatformEnum.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/config/AiAutoConfiguration.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/config/AiAutoConfiguration.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/config/YudaoAiProperties.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/config/YudaoAiProperties.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/AiModelFactory.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/AiModelFactory.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/AiModelFactoryImpl.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/AiModelFactoryImpl.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/grok/GrokChatModel.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/grok/GrokChatModel.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/hunyuan/HunYuanChatModel.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/hunyuan/HunYuanChatModel.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/siliconflow/SiliconFlowChatModel.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/siliconflow/SiliconFlowChatModel.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/AiWebSearchClient.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/AiWebSearchClient.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/AiWebSearchRequest.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/AiWebSearchRequest.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/AiWebSearchResponse.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/AiWebSearchResponse.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/bocha/AiBoChaWebSearchClient.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/bocha/AiBoChaWebSearchClient.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/chat/AiChatMessageServiceImpl.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/chat/AiChatMessageServiceImpl.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/model/AiModelServiceImpl.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/model/AiModelServiceImpl.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/util/AiUtils.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/util/AiUtils.java)
- [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/util/FileTypeUtils.java](yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/util/FileTypeUtils.java)
- [yudao-module-ai/src/test/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/chat/HunYuanChatModelTests.java](yudao-module-ai/src/test/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/chat/HunYuanChatModelTests.java)
- [yudao-module-ai/src/test/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/chat/SiliconFlowChatModelTests.java](yudao-module-ai/src/test/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/chat/SiliconFlowChatModelTests.java)
- [yudao-module-ai/src/test/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/chat/TongYiChatModelTests.java](yudao-module-ai/src/test/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/chat/TongYiChatModelTests.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/vo/file/FileCreateReqVO.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/vo/file/FileCreateReqVO.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/vo/file/FileRespVO.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/vo/file/FileRespVO.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/dal/dataobject/file/FileDO.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/dal/dataobject/file/FileDO.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/db/DatabaseTableServiceImpl.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/db/DatabaseTableServiceImpl.java)

</details>



## Purpose and Scope

The AI Integration module (`yudao-module-ai`) provides a comprehensive suite of artificial intelligence capabilities to the platform. Built on **Spring AI 1.1.5**, it enables multi-platform LLM chat interactions, Retrieval-Augmented Generation (RAG) with vector knowledge bases, image and music generation, and advanced tool-calling mechanisms including Model Context Protocol (MCP) support.

The system supports over 15 AI providers, including domestic Chinese leaders (Tongyi, Baidu, DeepSeek, Zhipu, Moonshot) and international services (OpenAI, Anthropic, Gemini, Ollama).

Sources: [yudao-module-ai/pom.xml:15-26](), [yudao-module-ai/pom.xml:77-145]()

---

## AI Module Architecture

The architecture bridges user requests to various AI models through a factory pattern and standardized service layers.

```mermaid
graph TB
    subgraph "Application Layer"
        CHAT_CTRL["AiChatMessageController"]
        KNOW_CTRL["AiKnowledgeController"]
    end
    
    subgraph "Service Layer"
        CHAT_SVC["AiChatMessageServiceImpl<br/>(Orchestration)"]
        MODEL_SVC["AiModelServiceImpl"]
        KNOW_SVC["AiKnowledgeSegmentServiceImpl"]
    end
    
    subgraph "AI Core Space"
        FACTORY["AiModelFactoryImpl<br/>(Model Factory)"]
        UTILS["AiUtils<br/>(Prompt/Options Builder)"]
        SEARCH["AiBoChaWebSearchClient"]
    end
    
    subgraph "Spring AI Entity Space"
        CHAT_MODEL["ChatModel Interface"]
        VEC_STORE["VectorStore Interface"]
        EMBED_MODEL["EmbeddingModel Interface"]
    end
    
    subgraph "External Providers"
        TONGYI["DashScopeChatModel"]
        DEEPSEEK["DeepSeekChatModel"]
        OPENAI["OpenAiChatModel"]
        QDRANT["QdrantVectorStore"]
    end
    
    CHAT_CTRL --> CHAT_SVC
    CHAT_SVC --> MODEL_SVC
    CHAT_SVC --> KNOW_SVC
    CHAT_SVC --> SEARCH
    CHAT_SVC --> UTILS
    
    MODEL_SVC --> FACTORY
    FACTORY --> CHAT_MODEL
    FACTORY --> EMBED_MODEL
    FACTORY --> VEC_STORE
    
    CHAT_MODEL --> TONGYI
    CHAT_MODEL --> DEEPSEEK
    CHAT_MODEL --> OPENAI
    VEC_STORE --> QDRANT
    
    style CHAT_SVC fill:#f9f9f9
    style FACTORY fill:#f9f9f9
```

**Architecture Overview Diagram**

Sources: [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/chat/AiChatMessageServiceImpl.java:79-138](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/AiModelFactoryImpl.java:136-141]()

---

## Key Sub-Systems

### AI Model Factory and Multi-Provider Support
The system utilizes a factory pattern to manage model instantiation. `AiModelFactoryImpl` handles the creation and caching of `ChatModel`, `ImageModel`, and `EmbeddingModel` instances. It supports dynamic configuration where API keys and base URLs can be provided per request or loaded from system settings.

For details, see [AI Model Factory and Multi-Provider Support](#9.1).

Sources: [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/AiModelFactory.java:14-114](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/config/AiAutoConfiguration.java:63-66]()

### Chat Service and Conversation Management
The `AiChatMessageServiceImpl` manages the lifecycle of AI conversations. It supports both synchronous (`sendMessage`) and streaming (`sendChatMessageStream`) responses. The service handles message persistence using `AiChatMessageDO`, role-based prompt construction, and context window management to ensure relevant history is passed to the LLM.

For details, see [Chat Service and Conversation Management](#9.2).

Sources: [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/chat/AiChatMessageServiceImpl.java:141-297](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/dal/dataobject/chat/AiChatMessageDO.java:35-126]()

### RAG and Knowledge Base Integration
The RAG system enables LLMs to access private data. Documents are processed using `TikaDocumentReader`, split into segments, and vectorized. The system supports multiple vector databases including **Qdrant**, **Milvus**, and **Redis**. During retrieval, it supports two-stage processing: similarity search followed by an optional reranking stage using models like `DashScopeRerankModel`.

For details, see [RAG and Knowledge Base Integration](#9.3).

Sources: [yudao-module-ai/pom.xml:147-183](), [yudao-module-ai/src/test/java/cn/iocoder/yudao/module/ai/framework/ai/core/model/chat/TongYiChatModelTests.java:104-127]()

### AI Tool Calling and Web Search
The system extends LLM capabilities through function calling. Tools are registered as Spring beans (e.g., `DirectoryListToolFunction`) and resolved via `ToolCallbackResolver`. It also integrates **BoCha AI** for real-time web search and supports the **Model Context Protocol (MCP)** for connecting to external tool servers.

For details, see [AI Tool Calling and Web Search](#9.4).

Sources: [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/chat/AiChatMessageServiceImpl.java:384-419](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/core/webserch/bocha/AiBoChaWebSearchClient.java:32-40]()

### Image and Music Generation
The module provides specialized interfaces for multi-modal AI. It integrates with **Midjourney** and **Stable Diffusion** for image generation and **Suno** for high-quality music creation. These are managed through dedicated properties in `YudaoAiProperties`.

For details, see [Image and Music Generation](#9.5).

Sources: [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/config/YudaoAiProperties.java:47-57](), [yudao-module-ai/pom.xml:110-113]()

---

## Data Flow: Natural Language to Code Execution

This diagram illustrates how a user's natural language request is transformed into code entities and eventually platform-specific model calls.

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_INPUT["'Search knowledge base and reply'"]
    end
    
    subgraph "Code Entity Space"
        REQ_VO["AiChatMessageSendReqVO<br/>(Request Object)"]
        MSG_DO["AiChatMessageDO<br/>(Database Record)"]
        PROMPT["org.springframework.ai.chat.prompt.Prompt"]
        CHAT_OPTS["ChatOptions<br/>(buildChatOptions)"]
    end
    
    subgraph "Platform Execution"
        PLATFORM["AiPlatformEnum<br/>(DEEP_SEEK, TONG_YI, etc.)"]
        IMPL["DeepSeekChatModel /<br/>DashScopeChatModel"]
    end
    
    USER_INPUT --> REQ_VO
    REQ_VO --> MSG_DO
    MSG_DO --> PROMPT
    PROMPT --> CHAT_OPTS
    CHAT_OPTS --> PLATFORM
    PLATFORM --> IMPL
```

**Request Processing Pipeline Diagram**

Sources: [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/chat/AiChatMessageServiceImpl.java:141-171](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/util/AiUtils.java:60-111](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/enums/model/AiPlatformEnum.java:16-45]()

---

## Configuration and Providers

The system is configured via `YudaoAiProperties`, allowing granular control over each provider.

| Platform | Enum Constant | Implementation Class | Multi-Modal |
| :--- | :--- | :--- | :--- |
| Tongyi (Aliyun) | `TONG_YI` | `DashScopeChatModel` | Yes |
| DeepSeek | `DEEP_SEEK` | `DeepSeekChatModel` | No |
| OpenAI | `OPENAI` | `OpenAiChatModel` | Yes |
| Gemini (Google) | `GEMINI` | `GeminiChatModel` | Yes |
| Doubao (ByteDance)| `DOU_BAO` | `DouBaoChatModel` | No |

Sources: [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/enums/model/AiPlatformEnum.java:20-43](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/util/AiUtils.java:44-58](), [yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/framework/ai/config/AiAutoConfiguration.java:78-131]()

---

