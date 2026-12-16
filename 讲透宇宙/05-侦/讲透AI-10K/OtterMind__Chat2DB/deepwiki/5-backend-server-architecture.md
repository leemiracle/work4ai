<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 5 Backend Server Architecture · fetched 2026-11-19 -->

# Backend Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/utils/eventSource.ts](chat2db-client/src/utils/eventSource.ts)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCharsetEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCharsetEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCollationEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCollationEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardSelector.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardSelector.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/user/TeamUserPageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/user/TeamUserPageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DashboardService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DashboardService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamUserService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamUserService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/UserService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/UserService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java)
- [chat2db-server/chat2db-server-start/pom.xml](chat2db-server/chat2db-server-start/pom.xml)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/AsyncContextRefreshedListener.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/AsyncContextRefreshedListener.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/thymeleaf/ThymeleafController.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/thymeleaf/ThymeleafController.java)
- [chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml](chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-release.yml](chat2db-server/chat2db-server-start/src/main/resources/application-release.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-test.yml](chat2db-server/chat2db-server-start/src/main/resources/application-test.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application.yml](chat2db-server/chat2db-server-start/src/main/resources/application.yml)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/param/PageQueryParam.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/param/PageQueryParam.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/request/PageQueryRequest.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/request/PageQueryRequest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/pom.xml](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/pom.xml)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/ConfigJson.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/ConfigJson.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/LoginUser.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/LoginUser.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java)
- [chat2db-server/chat2db-server-web-start/src/main/java/ai/chat2db/server/web/start/controller/thymeleaf/ThymeleafController.java](chat2db-server/chat2db-server-web-start/src/main/java/ai/chat2db/server/web/start/controller/thymeleaf/ThymeleafController.java)
- [chat2db-server/chat2db-server-web-start/src/main/resources/application.yml](chat2db-server/chat2db-server-web-start/src/main/resources/application.yml)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/pom.xml](chat2db-server/chat2db-server-web/chat2db-server-web-api/pom.xml)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDocController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDocController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/event/TemplateEvent.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/event/TemplateEvent.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DmlRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DmlRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/SystemVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/SystemVO.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java)
- [chat2db-server/pom.xml](chat2db-server/pom.xml)

</details>



The Chat2DB backend is a Spring Boot application designed with a modular, layered architecture to support multi-database compatibility, AI integration, and flexible deployment (both desktop sidecar and standalone server). It manages the lifecycle of database connections, provides a unified interface for SQL execution, and serves the frontend via a RESTful API.

### Module Structure

The project is organized into several Maven modules to enforce separation of concerns:

| Module | Purpose |
| :--- | :--- |
| `chat2db-server-start` | The entry point. Contains the `Application` class and global configurations [chat2db-server/chat2db-server-start/pom.xml:12-14](). |
| `chat2db-server-web` | Contains REST controllers and web-related logic (API, Admin, and Common) [chat2db-server/pom.xml:35-35](). |
| `chat2db-server-domain` | The core business logic layer, divided into `api`, `core`, and `repository` [chat2db-server/pom.xml:70-83](). |
| `chat2db-spi` | The Service Provider Interface defining how Chat2DB interacts with different databases [chat2db-server/pom.xml:96-98](). |
| `chat2db-plugins` | Concrete implementations of the SPI for specific databases (MySQL, PostgreSQL, etc.) [chat2db-server/pom.xml:100-103](). |
| `chat2db-server-tools` | Shared utility classes and common models [chat2db-server/pom.xml:34-34](). |

**Sources:** [chat2db-server/pom.xml:30-39](), [chat2db-server/chat2db-server-start/pom.xml:12-14]()

---

### Layered Architecture & Request Flow

Chat2DB follows a traditional layered approach, ensuring that web-specific logic is decoupled from business rules and database-specific implementations.

#### Logic Flow Diagram
This diagram illustrates how a request (e.g., fetching table metadata) flows from the Controller down to the database-specific Plugin.

```mermaid
graph TD
    subgraph "Web Layer"
        A["TableController"]
    end

    subgraph "Domain Layer"
        B["TableServiceImpl (Core)"]
        C["TableService (API Interface)"]
    end

    subgraph "SPI & Plugin Layer"
        D["Chat2DBContext"]
        E["MetaData Interface"]
        F["MySQL Plugin (Implementation)"]
    end

    A -->|Calls| C
    C -->|Implemented by| B
    B -->|Sets Context| D
    B -->|Invokes| E
    E -->|Resolved to| F
```
**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/pom.xml:17-33](), [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java:21-21]()

---

### Key Components

#### 1. SPI & Database Plugins
The SPI layer abstracts database operations. When a request arrives, the `Chat2DBContext` is populated with connection information, allowing the system to dynamically route calls to the correct plugin (e.g., `MysqlCollationEnum` or specific `SqlBuilder` implementations).
For details, see [SPI (Service Provider Interface) Layer](#5.1) and [Database Plugin System](#5.2).

#### 2. Domain & Persistence
The domain layer handles business logic such as connection management, AI prompt construction, and user permissions. It uses an embedded H2 database for local metadata storage and MyBatis Plus for repository operations [chat2db-server/chat2db-server-start/pom.xml:53-66]().
For details, see [Domain Layer & Data Persistence](#5.3).

#### 3. Web & API Layer
The web layer exposes REST endpoints. It includes an interceptor chain, `Chat2dbWebMvcConfigurer`, which manages user sessions and security contexts [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java:46-46]().
For details, see [REST API Controllers](#5.4).

---

### Server Configuration & Lifecycle

The server initializes by setting up local configuration files in the user's home directory (`.chat2db`) and managing process IDs to prevent duplicate instances [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:20-30]().

#### Application Startup Entity Map
This diagram bridges the high-level startup sequence to specific code entities.

```mermaid
graph LR
    subgraph "Process Initialization"
        Init["ConfigUtils.initProcess()"]
        H2["Dbutils.init()"]
    end

    subgraph "Spring Context"
        App["Application.class"]
        MVC["Chat2dbWebMvcConfigurer"]
        Profiles["application.yml"]
    end

    Init -->|Writes PID| PIDFile[".chat2db/config/devapp.pid"]
    H2 -->|Setup Local DB| MetaDB["H2 Embedded"]
    App -->|Scans| MVC
    App -->|Loads| Profiles
```

**Key Files:**
- **`Application.java`**: Triggers `ConfigUtils.initProcess()` and `Dbutils.init()` before starting the Spring context [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java:29-35]().
- **`application.yml`**: Defines profiles (`dev`, `test`, `release`), i18n basenames, and AI provider defaults [chat2db-server/chat2db-server-start/src/main/resources/application.yml:1-55]().
- **`Chat2dbWebMvcConfigurer`**: Configures the `AsyncHandlerInterceptor` to populate `ContextUtils` with `LoginUser` data for every request [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java:66-98]().

**Sources:** [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java:27-36](), [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:117-160](), [chat2db-server/chat2db-server-start/src/main/resources/application.yml:1-10]()

---

