<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 2 Backend Architecture · fetched 2026-11-12 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx)
- ai-fusion-video-web/package.json
- ai-fusion-video/pom.xml
- ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AsyncConfig.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/PipelineRunStatusRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/RunningPipelineRunRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/storyboard/StoryboardEpisode.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PipelineCursorParser.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/RunCursor.java
- ai-fusion-video/src/main/resources/db/migration/V1.0.5.0.2__add_episode_compose_video.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializerTests.java

</details>



The backend of **AI Fusion Video** is built on **Spring Boot 3.5** and **Java 21**, operating as an AI-orchestrated server that manages multi-agent workflows, media generation pipelines, and secure multi-tenant data access [ai-fusion-video/pom.xml:9-39]().

---

### Package Layout & Request Lifecycle

The codebase is organized by functional domain and infrastructure concerns. The standard request lifecycle flows from REST controllers through service layers, integrating with the AgentScope ecosystem and asynchronous queues.

#### High-Level Package Structure
*   `com.stonewu.fusion.controller`: REST endpoints, pipeline controllers, and assistant APIs.
*   `com.stonewu.fusion.service`: Business logic orchestration, AI services, and durable run management.
*   `com.stonewu.fusion.config`: Spring configuration beans (Time Zone, Async, Security, WebMvc).
*   `com.stonewu.fusion.common`: Cross-cutting concerns such as `GlobalExceptionHandler` and `BusinessException`.
*   `com.stonewu.fusion.entity`: MyBatis-Plus POJOs and relational domain models.

#### Request Flow Diagram
The following diagram bridges the **Natural Language Space** (User Actions) to the **Code Entity Space** (Spring Boot Components).

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User browser request"]
    end

    subgraph "Code Entity Space"
        Filter["TokenAuthenticationFilter"]
        Controller["AiPipelineController / ProjectController"]
        Service["ProjectService / PipelineCursorParser"]
        GlobalHandler["GlobalExceptionHandler"]
    end

    subgraph "Infrastructure Space"
        DB[("MySQL afv_*")]
        RedisStream["Redis Streams"]
    end

    User -->|"HTTP Request + JWT"| Filter
    Filter -->|"SecurityContext"| Controller
    Controller --> Service
    Service -->|"JPA / MyBatis"| DB
    Service -->|"Async Event / SSE"| RedisStream
    Controller -.->|"Exception"| GlobalHandler
```
**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:20-91](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PipelineCursorParser.java:8-40]()

---

### Configuration Beans & Bootstrapping

The application initializes core runtime properties prior to context loading:
*   **Time Zone Initialization**: `ApplicationTimeZoneInitializer` reads the `app.time-zone` property and configures the default system `TimeZone` and `ZoneId` before Spring beans are instantiated [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java:10-28]().
*   **Asynchronous Processing**: `AsyncConfig` enables Spring's `@Async` capabilities and defines virtual-thread-backed executors such as `videoComposeExecutor` (utilizing JDK 21 virtual threads with concurrency limits for FFmpeg tasks) and `mvcAsyncExecutor` for reactive dispatch [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AsyncConfig.java:13-77]().

**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java:10-28](), [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AsyncConfig.java:13-77]()

---

### Global Exception Handling

Centralized error handling is implemented via `GlobalExceptionHandler`, translating domain exceptions into standard HTTP responses:
*   `BusinessException`: Mapped dynamically based on error codes to appropriate HTTP statuses [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:23-32]().
*   **Validation Errors**: `MethodArgumentNotValidException` and `BindException` return `400 Bad Request` with constraint messages [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:34-46]().
*   **Security Exceptions**: `BadCredentialsException` and `AccessDeniedException` translate to `401 Unauthorized` and `403 Forbidden` respectively [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:48-58]().
*   **SSE / IO Exceptions**: Client disconnections (such as broken pipes or connection resets during SSE streaming) are safely caught and downgraded to debug logs [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:67-83]().

**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:20-91]()

---

### Core Subsystems

The backend functionality is organized into specialized subsystems. For detailed architectural documentation, refer to the corresponding child pages:

*   **Security & Authentication**: JWT dual-token strategy, `TokenService`, `SecurityConfig`, CORS properties, and `OwnerScope` multi-tenancy. For details, see [Security & Authentication](#2.1).
*   **AI Provider Layer**: `AbstractAiProvider` abstraction, concrete provider integrations (OpenAI, DashScope, Anthropic, Gemini, Ollama, GoogleFlow), proxy support, and capability models. For details, see [AI Provider Layer](#2.2).
*   **AgentScope Multi-Agent System**: AgentScope v2 runtime, kernel harness, durable execution runs/events, tools, prompts, skills, and SSE pipeline APIs. For details, see [AgentScope Multi-Agent System](#2.3).
*   **Media Generation Pipeline**: Redis-queue-based image and video task processing, strategy dispatch, async polling, and FFmpeg video composition. For details, see [Media Generation Pipeline](#2.4).
*   **Storage Layer**: `MediaStorageService` facade, `StorageStrategy` interface (Local and S3 backends), and media URL resolution. For details, see [Storage Layer](#2.5).
*   **Database Schema & Migrations**: MySQL `afv_*` relational schema, Flyway migration history, and MyBatis-Plus configuration. For details, see [Database Schema & Migrations](#2.6).
*   **Backend Testing & Build Contracts**: Unit and integration test strategies (`*IT` classes, testcontainers), API dependency contracts, and Jackson compatibility checks. For details, see [Backend Testing & Build Contracts](#2.7).

**Sources:** [ai-fusion-video/pom.xml:9-204](), [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:20-91]()

---

