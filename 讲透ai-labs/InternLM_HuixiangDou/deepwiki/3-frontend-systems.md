<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/HuixiangDou · page 3 Frontend Systems · fetched 2026-11-19 -->

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huixiangdou/service/config.py](huixiangdou/service/config.py)
- [web/README.md](web/README.md)
- [web/front-end/src/locales/en-US/home.ts](web/front-end/src/locales/en-US/home.ts)
- [web/front-end/src/locales/zh-CN/home.ts](web/front-end/src/locales/zh-CN/home.ts)
- [web/front-end/src/pages/home/home.module.less](web/front-end/src/pages/home/home.module.less)
- [web/front-end/src/pages/home/home.tsx](web/front-end/src/pages/home/home.tsx)
- [web/model/chat.py](web/model/chat.py)
- [web/model/huixiangdou.py](web/model/huixiangdou.py)
- [web/service/agent.py](web/service/agent.py)
- [web/service/cache.py](web/service/cache.py)
- [web/service/chat.py](web/service/chat.py)

</details>



This document provides a comprehensive overview of the frontend systems in HuixiangDou, including the web interface, WeChat and Lark (Feishu) integrations, and how they communicate with the backend services. For information about the backend systems that process the queries, see [Backend Systems](#4).

## Introduction

HuixiangDou provides multiple frontend interfaces to make the knowledge assistant accessible across different platforms. The frontend systems are responsible for:

1. Providing a web interface for direct user interaction
2. Integrating with messaging platforms (WeChat and Lark/Feishu)
3. Managing chat state and queries
4. Handling image uploads and processing
5. Communicating with the backend systems through Redis queues

## Frontend Architecture

The overall frontend architecture is comprised of various interfaces that connect to the backend through integration agents and a messaging system.

```mermaid
graph TB
    User(("User"))
    
    subgraph "Frontend Interfaces"
        WebUI["Web UI"]
        WeChat["WeChat"]
        Lark["Lark/Feishu"]
    end
    
    subgraph "Integration Layer"
        WebService["Chat Service"]
        WechatAgent["Wechat Agent"]
        LarkAgent["Lark Agent"]
    end
    
    subgraph "Communication Layer"
        RedisQueue[("Redis Queues")]
    end
    
    Backend["Backend Systems"]
    
    User --> WebUI
    User --> WeChat
    User --> Lark
    
    WebUI --> WebService
    WeChat --> WechatAgent
    Lark --> LarkAgent
    
    WebService --> RedisQueue
    WechatAgent --> RedisQueue
    LarkAgent --> RedisQueue
    
    RedisQueue --> Backend
    Backend --> RedisQueue
```

Sources: [web/README.md:5-11](), [web/service/agent.py](), [web/service/chat.py]()

## Web Interface

The web interface provides a user-friendly way to interact with HuixiangDou. It includes a login page, knowledge base management, and a chat interface.

### Home Page

The home page serves as the entry point to the web interface. It features:

1. A login form to access or create a knowledge base
2. System statistics (number of knowledge bases, WeChat/Lark integrations, users served)
3. Language selection (supports English and Chinese localization)

```mermaid
sequenceDiagram
    actor User
    participant HomeUI as "Home Page"
    participant API as "API Server"
    participant DB as "Knowledge Base"
    
    User->>HomeUI: Enter knowledge base name & password
    HomeUI->>API: loginBean(name, password)
    API->>DB: Validate or create knowledge base
    DB-->>API: Return feature store ID
    API-->>HomeUI: Success/Error response
    alt Success
        HomeUI->>User: Navigate to knowledge base detail
    else Error
        HomeUI->>User: Display error message
    end
```

The home page displays statistics about system usage, including:
- Total knowledge bases ("beans")
- Monthly active knowledge bases
- WeChat integrations
- Lark/Feishu integrations
- Total chat counts
- Unique user interactions

Sources: [web/front-end/src/pages/home/home.tsx](), [web/front-end/src/locales/zh-CN/home.ts](), [web/front-end/src/locales/en-US/home.ts]()

## Chat System

The chat system handles conversations between users and HuixiangDou through various interfaces. It manages chat state, processes queries, and handles responses.

### Chat Service

The `ChatService` class is a core component that:
1. Processes chat requests
2. Generates unique query IDs
3. Handles image uploads
4. Creates and submits chat tasks to the backend
5. Manages response retrieval

```mermaid
classDiagram
    class ChatService {
        +chat_online(body: ChatRequestBody) async
        +fetch_response(body: ChatOnlineResponseBody) async
        +chat_by_agent(body, type, detail, user_id, query_id) boolean
        +generate_query_id(content) string
        +_store_images(images, query_id) List~string~
        +gen_image_store_path(query_id, name, agent) string
        +case_feedback(body: ChatCaseFeedbackBody) async
    }
    
    class ChatRequestBody {
        +content: string
        +images: List~string~
        +history: List~HxdTaskChatHistory~
    }
    
    class ChatQueryInfo {
        +featureStoreId: string
        +queryId: string
        +type: ChatType
        +request: ChatRequestBody
        +response: ChatResponse
        +detail: object
    }
    
    class ChatType {
        <<enumeration>>
        LARK
        WECHAT
        ONLINE
    }
    
    ChatService --> ChatRequestBody: processes
    ChatService --> ChatQueryInfo: creates and manages
    ChatQueryInfo --> ChatType: has
```

Sources: [web/service/chat.py](), [web/model/chat.py]()

### Chat Flow

When a user sends a message via any frontend interface, the system follows this general flow:

```mermaid
graph TD
    UserQuery["User Query\n(text/image)"]
    
    subgraph "Frontend Processing"
        QueryProcessing["Parse Query"]
        GenerateID["Generate Query ID"]
        StoreImages["Store Images\n(if present)"]
        CreateTaskPayload["Create Task Payload"]
    end
    
    subgraph "Redis Communication"
        SendTask["Send Task to Queue"]
        MonitorResponse["Monitor for Response"]
    end
    
    subgraph "Response Handling"
        ProcessResponse["Process Response"]
        FormatOutput["Format Output\nfor Interface"]
    end
    
    UserResponse["Response to User"]
    
    UserQuery --> QueryProcessing
    QueryProcessing --> GenerateID
    GenerateID --> StoreImages
    StoreImages --> CreateTaskPayload
    CreateTaskPayload --> SendTask
    SendTask --> MonitorResponse
    MonitorResponse --> ProcessResponse
    ProcessResponse --> FormatOutput
    FormatOutput --> UserResponse
```

Sources: [web/service/chat.py:25-78](), [web/service/agent.py:305-389]()

## Messaging Platform Integrations

HuixiangDou integrates with popular messaging platforms to make the knowledge assistant accessible in group chats and direct messages.

### Lark/Feishu Integration

The Lark (also known as Feishu) integration enables HuixiangDou to be used within Lark workspaces. The `LarkAgent` class handles:

1. Processing incoming messages from Lark
2. Extracting text content and handling @mentions
3. Processing and storing images
4. Sending queries to the appropriate knowledge base
5. Responding back to Lark chats

```mermaid
sequenceDiagram
    actor User
    participant LarkChat as "Lark Chat"
    participant LarkAPI as "Lark API"
    participant LarkAgent as "LarkAgent"
    participant ChatSvc as "ChatService"
    participant Redis as "Redis Queues"
    participant Backend as "Backend System"
    
    User->>LarkChat: Send message (text/@mention/image)
    LarkChat->>LarkAPI: Event webhook
    LarkAPI->>LarkAgent: _on_im_message_received()
    LarkAgent->>LarkAgent: _parse_lark_content()
    
    alt Contains Image
        LarkAgent->>LarkAgent: _store_image()
    end
    
    LarkAgent->>ChatSvc: chat_by_agent()
    ChatSvc->>Redis: Push task
    
    Backend->>Redis: Process task
    Backend->>Redis: Push response
    
    LarkAgent->>Redis: Poll for response
    LarkAgent->>LarkAPI: response_callback()
    LarkAPI->>LarkChat: Display response
    LarkChat->>User: Show response
```

Sources: [web/service/agent.py:32-304]()

### WeChat Integration

The WeChat integration allows HuixiangDou to be used in WeChat groups. The `WechatAgent` class handles:

1. Processing incoming messages from WeChat
2. Handling text and image messages
3. Sending queries to the appropriate knowledge base
4. Polling for responses
5. Delivering responses back to WeChat

```mermaid
sequenceDiagram
    actor User
    participant WeChat as "WeChat Group"
    participant WechatAgent as "WechatAgent"
    participant ChatSvc as "ChatService"
    participant Redis as "Redis Queues"
    participant Backend as "Backend System"
    
    User->>WeChat: Send message (text/image)
    WeChat->>WechatAgent: action()
    
    alt Contains Image
        WechatAgent->>WechatAgent: _store_image()
    end
    
    WechatAgent->>ChatSvc: chat_by_agent()
    WechatAgent->>Redis: Record query_id_to_fetch
    ChatSvc->>Redis: Push task
    
    Backend->>Redis: Process task
    Backend->>Redis: Push response
    
    WeChat->>WechatAgent: Poll for response
    WechatAgent->>Redis: _fetch_response()
    WechatAgent->>WeChat: Return response
    WeChat->>User: Show response
```

Sources: [web/service/agent.py:306-389]()

## Frontend-Backend Communication

Communication between the frontend and backend systems is facilitated through Redis queues, which act as a message bus.

### Redis Queue System

The Redis queuing system enables asynchronous communication between frontend interfaces and backend processing components:

```mermaid
graph LR
    subgraph "Frontend"
        WebUI["Web UI"]
        LarkAgent["Lark Agent"]
        WechatAgent["WeChat Agent"]
    end
    
    subgraph "Redis Queues"
        TaskQueue["Task Queue"]
        ResponseQueue["Response Queue"]
    end
    
    subgraph "Backend"
        TaskProcessor["Task Processor"]
        Pipeline["Pipeline System"]
    end
    
    WebUI -->|"HxdTask (CHAT)"| TaskQueue
    LarkAgent -->|"HxdTask (CHAT)"| TaskQueue
    WechatAgent -->|"HxdTask (CHAT)"| TaskQueue
    
    TaskQueue --> TaskProcessor
    TaskProcessor --> Pipeline
    Pipeline --> ResponseQueue
    
    ResponseQueue -->|"ChatResponse"| WebUI
    ResponseQueue -->|"ChatResponse"| LarkAgent
    ResponseQueue -->|"ChatResponse"| WechatAgent
```

Sources: [web/README.md:5-11](), [web/service/chat.py](), [web/model/huixiangdou.py]()

### Chat Query Information Flow

Chat queries follow a structured flow through the system:

```mermaid
graph TD
    UserQuery["User Query"] --> ChatRequestBody
    
    subgraph "Request Structure"
        ChatRequestBody["ChatRequestBody\n- content\n- images\n- history"]
        --> ChatQueryInfo["ChatQueryInfo\n- featureStoreId\n- queryId\n- type\n- request\n- response\n- detail"]
    end
    
    ChatQueryInfo --> HxdTask["HxdTask\n- type: CHAT\n- payload"]
    
    HxdTask --> RedisQueue["Redis Queue"]
    RedisQueue --> Backend["Backend Processing"]
    
    Backend --> ResponseQueue["Response Queue"]
    ResponseQueue --> ChatResponse["ChatResponse\n- code\n- state\n- text\n- references"]
    
    ChatResponse --> ChatQueryInfo
    ChatQueryInfo --> UserInterface["User Interface"]
```

Sources: [web/model/chat.py](), [web/model/huixiangdou.py](), [web/service/cache.py]()

## Data Management and Caching

The frontend systems use Redis for caching query information, responses, and various statistics.

### Chat Cache System

The `ChatCache` class manages:

1. Query requests and responses
2. Feedback on chat cases (good/bad)
3. Query ID tracking for polling mechanisms
4. Usage statistics for platforms and users

This caching system enables efficient response retrieval, platform usage tracking, and system statistics collection.

```mermaid
classDiagram
    class ChatCache {
        +set_query_request(query_id, feature_store_id, info)
        +set_query_response(query_id, feature_store_id, response)
        +get_query_info(query_id, feature_store_id)
        +mget_query_info(query_id_list, feature_store_id)
        +update_case_feedback(feature_store_id, case_type, feedback)
        +record_query_id_to_fetch(feature_store_id, query_id)
        +mget_query_id_to_fetch(feature_store_id)
        +mark_query_id_complete(feature_store_id, query_id_list)
        +mark_agent_used(agent_identifier, agent)
        +hlen_agent_used(agent)
        +mark_monthly_active(feature_store_id)
        +get_monthly_active()
        +add_inference_number()
        +get_inference_number()
        +mark_unique_inference_user(user_identifier, agent)
        +get_unique_inference_user_number()
    }
```

Sources: [web/service/cache.py]()

## Configuration and Deployment

To deploy the frontend systems, several configuration steps are required:

1. Redis server setup with proper authentication
2. Environment variable configuration for Redis connection, JWT secrets, and endpoints
3. For WeChat and Lark integrations, additional configuration for webhook endpoints

Key environment variables include:
- `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`: Redis connection settings
- `JWT_SECRET`: For securing web sessions
- `SERVER_PORT`: Port for the backend server
- `HUIXIANGDOU_MESSAGE_ENDPOINT`: Public endpoint for messaging platform callbacks
- `COOKIE_SECURE`: Security setting for HTTPS connections

Sources: [web/README.md:14-73]()

## Summary

The frontend systems of HuixiangDou provide flexible access to the knowledge assistant through:

1. A web interface for direct interaction
2. WeChat integration for group chats
3. Lark/Feishu integration for workspace communication

These interfaces communicate with the backend systems through Redis queues, enabling asynchronous processing and stateless backend architecture. The design allows for horizontal scaling of backend components while maintaining a consistent user experience across all frontend interfaces.

---

