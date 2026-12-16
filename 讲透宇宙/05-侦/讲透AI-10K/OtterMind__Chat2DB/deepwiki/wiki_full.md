# Page: Chat2DB Overview

# Chat2DB Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG_CN.md](CHANGELOG_CN.md)
- [CHAT2DB_AI_SQL.md](CHAT2DB_AI_SQL.md)
- [Chat2DB_LICENSE](Chat2DB_LICENSE)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [chat2db-client/readme.md](chat2db-client/readme.md)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.less](chat2db-client/src/components/SearchResult/components/TableBox/index.less)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx](chat2db-client/src/components/SearchResult/components/TableBox/index.tsx)
- [chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts](chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java)
- [chat2db-server/chat2db-spi/pom.xml](chat2db-server/chat2db-spi/pom.xml)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java)

</details>



Chat2DB is an AI-powered database client and SQL workspace designed for developers, DBAs, and data analysts. It integrates Large Language Models (LLMs) to provide natural language to SQL conversion, SQL optimization, and intelligent data reporting across more than 16 database types [README.md:1-53]().

The system is built as a multi-tier application with a React-based frontend and a Spring Boot backend, supporting both standalone desktop installation (via Electron) and centralized web deployment (via Docker or JAR) [README.md:57-180]().

## System Architecture

Chat2DB follows a classic client-server architecture, but with a specialized SPI (Service Provider Interface) layer to handle the diversity of supported database dialects.

### High-Level Component Relationship
The following diagram illustrates how user interactions in the UI flow through the backend services to the database engines.

**Architecture Flow: UI to Database**
```mermaid
graph LR
    subgraph "Frontend (chat2db-client)"
        "MonacoEditor" -- "SQL String" --> "sql.ts Service"
        "TableBox" -- "CRUD Edits" --> "sql.ts Service"
    end

    subgraph "Backend (chat2db-server)"
        "sql.ts Service" -- "REST/WS" --> "RdbDmlController"
        "RdbDmlController" --> "SQLExecutor"
        "SQLExecutor" --> "JdbcUtils"
        "JdbcUtils" --> "IDriverManager"
    end

    subgraph "External"
        "IDriverManager" --> "Target DB (MySQL/PG/Oracle)"
        "ChatController" --> "AI Provider (OpenAI/Azure)"
    end
```
**Sources:** [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:27-44](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:145-163](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java:1-20]()

## Key Features

*   **Intelligent SQL Generation**: Natural language to SQL (NL2SQL), SQL explanation, and dialect conversion [CHAT2DB_AI_SQL.md:1-29]().
*   **Visual Database Management**: Visual table editors, index management, and schema synchronization [README.md:79-82]().
*   **Multi-Database Support**: Native support for MySQL, PostgreSQL, Oracle, SQLServer, ClickHouse, MongoDB, Redis, and more [README.md:46-48]().
*   **Data Workspace**: A high-performance data grid (`TableBox`) supporting staged CRUD edits, export, and pagination [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:107-161]().
*   **Team Collaboration**: Shared data sources and access control for enterprise environments [README_CN.md:239-242]().

## Deployment Modes

Chat2DB can be deployed in three primary modes to suit different security and collaboration needs. For detailed instructions, see [Getting Started & Deployment](#1.1).

| Mode | Technology | Use Case |
| :--- | :--- | :--- |
| **Desktop App** | Electron + Java Sidecar | Individual developer use; local-first experience. |
| **Docker** | Containerized Web App | Team collaboration; centralized management of credentials. |
| **Standalone JAR** | Spring Boot Executable | Lightweight server deployment on existing infrastructure. |

**Sources:** [README.md:57-180](), [chat2db-client/readme.md:11-16]()

## Release Pipeline

The project uses GitHub Actions to automate the build process for all platforms. This includes compiling the Java backend, building the React frontend, and packaging the Electron app for Windows, macOS, and Linux. For details, see [CI/CD & Release Pipeline](#1.2).

**Code Entity Space: Build & Release**
```mermaid
graph TD
    "pom.xml" -- "Maven Build" --> "chat2db-server.jar"
    "package.json" -- "Yarn Build" --> "Frontend Static Files"
    "Frontend Static Files" -- "Copy to" --> "static/front"
    "chat2db-server.jar" & "static/front" -- "Electron Builder" --> "Chat2DB.dmg/exe"
    
    subgraph "Backend Modules"
        "chat2db-spi"
        "chat2db-server-web"
        "chat2db-server-start"
    end
```
**Sources:** [chat2db-client/readme.md:14-16](), [chat2db-server/chat2db-spi/pom.xml:1-15](), [.gitignore:21-22]()

## Subsystem Navigation

*   [Getting Started & Deployment](#1.1) — Environment requirements and setup guides.
*   [CI/CD & Release Pipeline](#1.2) — Technical details on the build and distribution process.
*   **Frontend Architecture** — Exploration of the UmiJS and React-based client.
*   **Backend Server Architecture** — Deep dive into the Spring Boot service and SPI layer.
*   **AI Integration** — How the system connects to LLMs for intelligent SQL features.
*   **Connection Management** — Handling JDBC drivers, SSH tunnels, and credential security.

**Sources:** [README.md:1-200](), [CHANGELOG.md:1-110]()

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pushdocker.yml](.github/workflows/pushdocker.yml)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [chat2db-client/readme.md](chat2db-client/readme.md)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCharsetEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCharsetEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCollationEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCollationEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardSelector.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardSelector.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DashboardService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DashboardService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/AsyncContextRefreshedListener.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/AsyncContextRefreshedListener.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/listener/DbhubTomcatConnectorCustomizer.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/listener/DbhubTomcatConnectorCustomizer.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/listener/FailedEventApplicationListener.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/listener/FailedEventApplicationListener.java)
- [chat2db-server/chat2db-server-start/src/main/resources/thymeleaf/template.html](chat2db-server/chat2db-server-start/src/main/resources/thymeleaf/template.html)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/ConfigJson.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/ConfigJson.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java)
- [chat2db-server/chat2db-server-web-start/src/main/resources/application.yml](chat2db-server/chat2db-server-web-start/src/main/resources/application.yml)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDocController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDocController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/event/TemplateEvent.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/event/TemplateEvent.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DmlRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DmlRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/util/SystemUtils.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/util/SystemUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/AppVersionVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/AppVersionVO.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/SystemVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/SystemVO.java)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-build.sh](docker/docker-build.sh)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-start.sh](docker/docker-start.sh)

</details>



This page provides technical instructions for setting up Chat2DB across various environments. Chat2DB is designed as a client-server application where the frontend (React/UmiJS) communicates with a Spring Boot backend. It can be deployed as a local desktop application (Electron), a standalone JAR, or a containerized Docker service.

## Environment Requirements

Before deployment, ensure the following environment specifications are met:

*   **Java Runtime**: JDK 17 or higher is required for the backend [docker/Dockerfile:2]().
*   **Node.js**: Version 16 or higher is required for frontend builds [chat2db-client/readme.md:14]().
*   **Package Manager**: `yarn` is mandatory for the frontend to ensure consistent lockfiles and environment variables [chat2db-client/readme.md:14]().
*   **Storage**: The application stores metadata in a local H2 database located at `~/.chat2db/db/` [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java:144-148]().
*   **Default Port**: The server listens on port `10824` by default [docker/Dockerfile:10]().

---

## Local Development Setup

The development workflow involves building the frontend static assets and then starting the Spring Boot application.

### 1. Frontend Build
Navigate to the `chat2db-client` directory and execute:
```bash
yarn install
yarn run build:web:prod
```
The build process generates static files in `chat2db-client/dist`. These must be copied to the backend's static resource directory for the server to serve the UI [chat2db-client/readme.md:14]().

### 2. Backend Startup
The backend is a Spring Boot application. The entry point is the `Application` class [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java:27-36]().

**Data Flow: Application Startup**
1.  **Process Initialization**: `ConfigUtils.initProcess()` checks for existing `app.pid` files and terminates previous instances to prevent port conflicts [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:117-154]().
2.  **Database Initialization**: A background thread runs `Dbutils.init()`, which sets up the local H2 connection pool and executes Flyway migrations [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java:31-33]().
3.  **Spring Context**: `SpringApplication.run` starts the web server and REST controllers.

**Sources:**
*   [chat2db-client/readme.md:14-16]()
*   [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java:29-35]()
*   [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:117-161]()

---

## Standalone JAR Deployment

For server-side deployment without Docker, you can package the application into a single executable JAR.

1.  **Package**: Run `mvn clean package -Dmaven.test.skip=true` from the root [chat2db-client/readme.md:14]().
2.  **Execution**: Run the resulting JAR located in `chat2db-server-web-start/target/`.
    ```bash
    java -jar chat2db-server-web-start.jar --spring.profiles.active=release
    ```

### System Configuration Persistence
The application maintains a configuration directory at `~/.chat2db`.
*   `config/config_{env}.json`: Stores system-wide settings like `systemUuid` [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:41-45]().
*   `config/client_uuid`: A unique identifier for the installation [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:47-53]().

**Sources:**
*   [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:20-54]()
*   [chat2db-server/chat2db-server-web-start/src/main/resources/application.yml]()

---

## Docker Deployment

Chat2DB provides a Dockerfile for containerized environments. The image is based on `openjdk:17` [docker/Dockerfile:2]().

### Building and Running
The build process is automated via GitHub Actions [ .github/workflows/pushdocker.yml:83-90](), but can be performed manually:
```bash
docker build -t chat2db:latest -f docker/Dockerfile .
docker run -p 10824:10824 chat2db:latest
```

### Docker Implementation Detail
The `ENTRYPOINT` configures the Spring profile to `release` and exposes port `10824` [docker/Dockerfile:10-12]().

**Deployment Architecture Diagram**

```mermaid
graph TD
    subgraph "Docker Container"
        A["Entrypoint (java -jar)"] --> B["Spring Boot Context"]
        B --> C["H2 Embedded DB (Local Meta)"]
        B --> D["REST API (Port 10824)"]
    end
    
    subgraph "External Storage"
        C -.-> E["/root/.chat2db (Volume Mount)"]
    end
    
    User["Web Browser / Client"] --> D
```

**Sources:**
*   [docker/Dockerfile:1-12]()
*   [.github/workflows/pushdocker.yml:83-90]()

---

## Desktop Electron App Installation

The desktop version wraps the web frontend and a sidecar Java process using Electron.

### Update Mechanism
The `SystemController` manages desktop-specific lifecycle events, including version detection and hot upgrades [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java:72-97]().

1.  **Check Version**: The client calls `/api/system/get_latest_version`. If `ModeEnum` is `DESKTOP`, it fetches metadata from the remote version URL [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java:74-84]().
2.  **Hot Upgrade**: If an update is triggered via `updateDesktopVersion`, the `SystemUtils.upgrade` function downloads a ZIP package, extracts it to the `versions` directory, and updates the local version file [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/util/SystemUtils.java:56-77]().

### Graceful Shutdown
When the desktop app closes, it calls `/api/system/stop`. This triggers `SSHManager.close()` to drop active tunnels and `SpringApplication.exit()` to shut down the backend context gracefully [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java:155-179]().

**Natural Language to Code Entity Space: Startup & Config**

| System Concept | Code Entity (Class/File) | Role |
| :--- | :--- | :--- |
| **Startup Logic** | `ai.chat2db.server.start.Application` | Main entry point for the JVM process [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java:27]() |
| **System UUID** | `ConfigJson.systemUuid` | Persistent unique ID for the installation [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/ConfigJson.java]() |
| **Version File** | `ConfigUtils.versionFile` | File tracking the current installed version on disk [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:35]() |
| **PID Manager** | `ConfigUtils.initProcess()` | Prevents multiple instances from running [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:117]() |
| **Migration** | `Dbutils.initFlyway()` | Manages H2 schema evolution on startup [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java:103]() |

**Sources:**
*   [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java:72-179]()
*   [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/util/SystemUtils.java:56-91]()
*   [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java:19-115]()

---

## Initial Configuration Steps

Once the application is running, users typically perform the following initial steps:

1.  **Database Migration**: On the first run, `Dbutils` checks the `latestStartupSuccessVersion` in `config.json`. If it differs from the current version, it runs `Flyway.migrate()` against the H2 database [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java:103-121]().
2.  **AI Setup**: Users configure AI providers (OpenAI, Chat2DB AI, etc.) which are stored via `ConfigService` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java:80-83]().
3.  **Connection Setup**: Users add database connections which are then tested via the SPI layer.

**Sources:**
*   [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java:103-121]()
*   [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/SystemController.java:47-55]()

---

# Page: CI/CD & Release Pipeline

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pushdocker.yml](.github/workflows/pushdocker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_test.yml](.github/workflows/release_test.yml)
- [.github/workflows/release_test_2.yml](.github/workflows/release_test_2.yml)
- [chat2db-client/.gitignore](chat2db-client/.gitignore)
- [chat2db-client/src/constants/chat.ts](chat2db-client/src/constants/chat.ts)
- [chat2db-client/src/main/analysis.js](chat2db-client/src/main/analysis.js)
- [chat2db-client/src/main/ga4.js](chat2db-client/src/main/ga4.js)
- [chat2db-client/src/main/index.js](chat2db-client/src/main/index.js)
- [chat2db-client/src/main/menu.js](chat2db-client/src/main/menu.js)
- [chat2db-client/src/main/package.json](chat2db-client/src/main/package.json)
- [chat2db-client/src/main/preload.js](chat2db-client/src/main/preload.js)
- [chat2db-client/src/main/utils.js](chat2db-client/src/main/utils.js)
- [chat2db-client/src/main/webpack.config.js](chat2db-client/src/main/webpack.config.js)
- [chat2db-client/src/main/yarn.lock](chat2db-client/src/main/yarn.lock)
- [chat2db-server/chat2db-server-start/src/main/resources/thymeleaf/template.html](chat2db-server/chat2db-server-start/src/main/resources/thymeleaf/template.html)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-build.sh](docker/docker-build.sh)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-start.sh](docker/docker-start.sh)
- [document/git/git.sh](document/git/git.sh)
- [document/sql/mysql.sql](document/sql/mysql.sql)

</details>



This page describes the automated build, packaging, and distribution infrastructure for Chat2DB. The system leverages GitHub Actions to orchestrate multi-platform desktop builds (Windows, macOS, Linux), Docker image generation, and cloud artifact storage.

## Release Strategy & Versioning

Chat2DB follows a tag-based release strategy. Official releases are triggered by pushing a tag matching the `v*` pattern [ .github/workflows/release.yml:7-9 ](). For testing purposes, internal builds are triggered by pushes to the `release_test` branch [ .github/workflows/release_test.yml:3-6 ]().

The version number is extracted from the git tag (e.g., `v1.0.0` becomes `1.0.0`) using the `github-substring-action` [ .github/workflows/release.yml:35-41 ](). This version is then injected into:
*   **Frontend**: Passed as `--app_version` during the UmiJS build [ .github/workflows/release.yml:147 ]().
*   **Backend**: Set as the `-Dclient.version` system property when the JAR is executed by the Electron shell [ chat2db-client/src/main/preload.js:26-26 ]().
*   **Artifacts**: Stored in a `version` file inside the distribution directory [ .github/workflows/release.yml:165-167 ]().

---

## Build Pipeline Architecture

The build process is a coordinated sequence involving the frontend (React/UmiJS), the backend (Spring Boot), and the desktop wrapper (Electron).

### Data Flow: Source to Artifact
The following diagram illustrates how source code entities are transformed into a distributable desktop application.

**Build Artifact Flow**
```mermaid
graph TD
    subgraph "Source Code"
        FE["chat2db-client (React)"]
        BE["chat2db-server (Spring Boot)"]
        ES["chat2db-client/src/main (Electron Shell)"]
    end

    subgraph "Build Phase"
        FE_Build["yarn run build:web:prod"]
        BE_Build["mvn clean package"]
        ES_Build["yarn run build (Webpack)"]
    end

    subgraph "Assembly"
        JRE["JRE Bundling"]
        JAR["chat2db-server-start.jar"]
        STATIC["chat2db-client/versions/VERSION/static/"]
    end

    FE --> FE_Build
    BE --> BE_Build
    ES --> ES_Build

    FE_Build -- "Copy to resources/static/front" --> BE_Build
    BE_Build -- "Output JAR" --> JAR
    JAR -- "Move to" --> STATIC
    JRE -- "Move to" --> STATIC
    ES_Build -- "Main Process JS" --> STATIC
    
    STATIC -- "electron-builder" --> RELEASE["Desktop Installer (.exe, .dmg, .AppImage)"]
```
**Sources:** [ .github/workflows/release.yml:143-156 ](), [ .github/workflows/release.yml:170-172 ](), [ .github/workflows/release.yml:175-180 ]().

---

## Multi-Platform Desktop Pipeline

The desktop release pipeline uses a build matrix to target Windows, macOS (x64 and ARM64), and Linux [ .github/workflows/release.yml:18-27 ]().

### 1. JRE Bundling and Security Configuration
Chat2DB bundles a platform-specific Java Runtime Environment (JRE) to ensure users do not need a pre-installed JDK. 
*   **Installation**: Uses `actions/setup-java` with the `jre` package type [ .github/workflows/release.yml:49-85 ]().
*   **TLS Modification**: To support older database versions, the pipeline programmatically modifies `java.security` to re-enable TLS 1.0 and 1.1 by removing them from `jdk.tls.disabledAlgorithms` [ .github/workflows/release.yml:87-102 ]().
*   **Distribution**: The JRE is copied into `chat2db-client/static/jre` before the Electron packaging step [ .github/workflows/release.yml:104-125 ]().

### 2. Electron Packaging
The packaging is handled by `samuelmeuli/action-electron-builder` [ .github/workflows/release.yml:185 ](). 
*   **Configuration**: Build arguments include `--win --x64`, `--mac --x64`, `--mac --arm64`, and `--linux` [ .github/workflows/release_test.yml:14-31 ]().
*   **Sidecar Integration**: The backend Spring Boot JAR (`chat2db-server-start.jar`) is placed in the `versions/${version}/static/` directory [ .github/workflows/release.yml:172 ]().
*   **Version Resolution**: The Electron main process uses `readVersion()` from `utils.js` to read the `version` file and determine the correct path to spawn the Java sidecar [ chat2db-client/src/main/utils.js:36-42 ](), [ chat2db-client/src/main/preload.js:9-10 ]().

### 3. macOS Notarization
For macOS builds, the pipeline performs Apple notarization to avoid "unidentified developer" warnings:
*   **Credentials**: Uses `MAC_APPLE_ID`, `MAC_APPLE_PASSWORD`, and `MAC_TEAM_ID` stored in GitHub Secrets [ .github/workflows/release_test.yml:150 ]().
*   **Submission**: Executes `xcrun notarytool submit` on the generated `.dmg` file [ .github/workflows/release_test.yml:151 ]().

---

## Docker Release Pipeline

The Docker workflow (`pushdocker.yml`) is triggered upon a GitHub Release publication [ .github/workflows/pushdocker.yml:7-8 ]().

### Multi-Arch Image Creation
The pipeline builds for both `linux/amd64` and `linux/arm64/v8` using Docker Buildx [ .github/workflows/pushdocker.yml:83-90 ]().

**Docker Build Implementation**
1.  **FE/BE Compilation**: Similar to the desktop build, the frontend is built and copied into the Spring Boot static resources [ .github/workflows/pushdocker.yml:47-53 ]().
2.  **Base Image**: Uses `openjdk:17` [ docker/Dockerfile:2 ]().
3.  **Entrypoint**: Executes the JAR with the `release` profile and sets the loader path for external libraries [ docker/Dockerfile:12 ]().

**Sources:** [ .github/workflows/pushdocker.yml:12-20 ](), [ docker/Dockerfile:1-12 ]().

---

## CI/CD Entity Relationship

This diagram maps the GitHub Action jobs to the specific scripts and tools used in the codebase.

**Pipeline Entity Map**
```mermaid
classDiagram
    class GitHubActions {
        <<Workflow>>
        release.yml
        pushdocker.yml
        release_test.yml
    }

    class BuildScripts {
        <<Tooling>>
        yarn build:web:prod
        mvn clean package
        electron-builder
    }

    class CodeEntities {
        <<Code>>
        preload.js : startServerForSpawn()
        utils.js : readVersion()
        Dockerfile : ENTRYPOINT
    }

    class Artifacts {
        <<Output>>
        chat2db-server-start.jar
        Chat2DB-Setup.exe
        Chat2DB.dmg
        chat2db/chat2db:latest
    }

    GitHubActions --> BuildScripts : "Triggers"
    BuildScripts --> Artifacts : "Generates"
    CodeEntities ..> Artifacts : "Wraps/Executes"
    
    GitHubActions -- "Sets" : app_version
    CodeEntities -- "Reads" : version file
```
**Sources:** [ .github/workflows/release.yml:147 ](), [ chat2db-client/src/main/preload.js:8-30 ](), [ chat2db-client/src/main/utils.js:36-42 ](), [ .github/workflows/pushdocker.yml:89 ]().

---

## Artifact Distribution

Final artifacts are distributed via several channels:
1.  **GitHub Releases**: Desktop installers are uploaded directly to the release page via `action-electron-builder` [ .github/workflows/release.yml:193 ]().
2.  **Aliyun OSS**: Testing builds and JAR files are uploaded to Aliyun OSS using `ossutil` for internal distribution and update detection [ .github/workflows/release_test_2.yml:172-181 ]().
3.  **Docker Hub**: Images are pushed to the `chat2db/chat2db` repository [ .github/workflows/pushdocker.yml:89 ]().

**Sources:** [ .github/workflows/release.yml:193 ](), [ .github/workflows/release_test_2.yml:181 ](), [ .github/workflows/pushdocker.yml:89 ]().

---

# Page: Frontend Architecture (chat2db-client)

# Frontend Architecture (chat2db-client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/.umirc.prod.desktop.ts](chat2db-client/.umirc.prod.desktop.ts)
- [chat2db-client/.umirc.prod.ts](chat2db-client/.umirc.prod.ts)
- [chat2db-client/.umirc.ts](chat2db-client/.umirc.ts)
- [chat2db-client/package.json](chat2db-client/package.json)
- [chat2db-client/src/blocks/AppTitleBar/index.less](chat2db-client/src/blocks/AppTitleBar/index.less)
- [chat2db-client/src/blocks/AppTitleBar/index.tsx](chat2db-client/src/blocks/AppTitleBar/index.tsx)
- [chat2db-client/src/blocks/Setting/AiSetting/index.tsx](chat2db-client/src/blocks/Setting/AiSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/index.less](chat2db-client/src/blocks/Setting/index.less)
- [chat2db-client/src/blocks/Setting/index.tsx](chat2db-client/src/blocks/Setting/index.tsx)
- [chat2db-client/src/components/Iconfont/index.less](chat2db-client/src/components/Iconfont/index.less)
- [chat2db-client/src/components/Iconfont/index.tsx](chat2db-client/src/components/Iconfont/index.tsx)
- [chat2db-client/src/components/Popularize/index.less](chat2db-client/src/components/Popularize/index.less)
- [chat2db-client/src/components/Popularize/index.tsx](chat2db-client/src/components/Popularize/index.tsx)
- [chat2db-client/src/hooks/usePollRequestService.ts](chat2db-client/src/hooks/usePollRequestService.ts)
- [chat2db-client/src/layouts/GlobalLayout/index.less](chat2db-client/src/layouts/GlobalLayout/index.less)
- [chat2db-client/src/layouts/GlobalLayout/index.tsx](chat2db-client/src/layouts/GlobalLayout/index.tsx)
- [chat2db-client/src/layouts/init/init.ts](chat2db-client/src/layouts/init/init.ts)
- [chat2db-client/src/pages/main/dashboard/index.less](chat2db-client/src/pages/main/dashboard/index.less)
- [chat2db-client/src/pages/main/index.less](chat2db-client/src/pages/main/index.less)
- [chat2db-client/src/pages/main/index.tsx](chat2db-client/src/pages/main/index.tsx)
- [chat2db-client/src/service/ai.ts](chat2db-client/src/service/ai.ts)
- [chat2db-client/src/service/base.ts](chat2db-client/src/service/base.ts)
- [chat2db-client/src/service/misc.tsx](chat2db-client/src/service/misc.tsx)
- [chat2db-client/src/service/outside.ts](chat2db-client/src/service/outside.ts)
- [chat2db-client/src/styles/global.less](chat2db-client/src/styles/global.less)
- [chat2db-client/src/theme/custom/light.less](chat2db-client/src/theme/custom/light.less)
- [chat2db-client/src/typings/ai.ts](chat2db-client/src/typings/ai.ts)
- [chat2db-client/src/typings/main.ts](chat2db-client/src/typings/main.ts)
- [chat2db-client/src/utils/file.ts](chat2db-client/src/utils/file.ts)
- [chat2db-client/src/utils/url.ts](chat2db-client/src/utils/url.ts)
- [chat2db-client/typings.d.ts](chat2db-client/typings.d.ts)
- [chat2db-client/yarn.lock](chat2db-client/yarn.lock)

</details>



The Chat2DB frontend is a modern React application built on the **UmiJS** framework. It is designed to run in two primary modes: as a standard web application and as a cross-platform desktop application powered by **Electron**. The architecture emphasizes a modular service layer, a centralized state management system, and a flexible theming engine to support diverse database management workflows.

### High-Level Architecture

The frontend follows a layered approach, separating the UI components from the business logic and API interactions.

```mermaid
graph TD
    subgraph "View Layer (React/AntD)"
        A["MainPage (Shell)"]
        B["Workspace Module"]
        C["Dashboard Module"]
        D["Connections Module"]
    end

    subgraph "Application Logic"
        E["UmiJS Router"]
        F["Zustand/Dva Stores"]
        G["i18n Engine"]
    end

    subgraph "Service Layer"
        H["createRequest (umi-request)"]
        I["API Modules (sql, ai, connection)"]
    end

    subgraph "Environment Bridge"
        J["Web (Browser)"]
        K["Electron (Desktop Shell)"]
    end

    A --> E
    E --> B
    E --> C
    E --> D
    B & C & D --> F
    F --> I
    I --> H
    H --> J
    H --> K
    K -- "IPC Bridge" --> J
```
**Sources:** [chat2db-client/.umirc.ts:22-57](), [chat2db-client/src/pages/main/index.tsx:73-236](), [chat2db-client/src/service/base.ts:128-221]()

---

### Build System & Environment Modes

Chat2DB uses UmiJS for its build pipeline, with specific configurations for web and desktop environments.

*   **Web Mode**: Standard build targeting modern browsers. The `publicPath` and `base` are typically set to `/` [chat2db-client/.umirc.ts:19-20]().
*   **Desktop Mode**: Built with `UMI_ENV=desktop`. This mode triggers specific logic, such as using the `electronApi` for window controls and platform-specific pathing [chat2db-client/package.json:18](), [chat2db-client/src/pages/main/index.tsx:83-88]().

| Script | Purpose | Environment Variables |
| :--- | :--- | :--- |
| `npm run start:web` | Local web development | `UMI_ENV=local` |
| `npm run build:desktop` | Production desktop build | `UMI_ENV=desktop` |
| `npm run build:prod` | Production web build | `UMI_ENV=prod` |

**Sources:** [chat2db-client/package.json:11-27](), [chat2db-client/.umirc.ts:118-123]()

---

### Electron Desktop Shell
In desktop mode, the application is wrapped in an Electron shell. This provides access to native OS features like window management, file system access, and the ability to spawn the Java backend as a sidecar process. Communication between the React frontend and the Electron main process occurs via a secure IPC bridge exposed as `window.electronApi`.

For details, see [Electron Desktop Shell](#2.1).

---

### Routing, Layout & Navigation
The application uses UmiJS's conventional and configuration-based routing. The `GlobalLayout` acts as the entry point, while the `MainPage` serves as the primary shell containing the navigation sidebar and the dynamic content area.

*   **Main Navigation**: Includes Workspace, Dashboard, Connections, and Team [chat2db-client/src/pages/main/index.tsx:38-71]().
*   **Dynamic Loading**: Components like `Workspace` and `Dashboard` are loaded into the `layoutRight` container based on the active tab [chat2db-client/src/pages/main/index.tsx:225-234]().

For details, see [Routing, Layout & Navigation](#2.2).

---

### Theming & Internationalization
Chat2DB supports multiple themes (Light, Dark) and languages. The system uses CSS variables injected into the document head to manage colors and spacing globally.

*   **Theming**: Custom variables are defined in `.less` files and integrated with Ant Design's design tokens [chat2db-client/src/styles/global.less:1-3]().
*   **i18n**: A key-based translation system supports English, Chinese, Japanese, and Turkish [chat2db-client/src/pages/main/index.tsx:9]().
*   **Icons**: A custom `Iconfont` component manages the loading and rendering of vector icons [chat2db-client/src/components/Iconfont/index.tsx:33-62]().

For details, see [Theming & Internationalization](#2.3).

---

### Service Layer & API Client
All backend communication is centralized in the service layer. It uses `umi-request` and a factory function `createRequest` to handle:
*   **Base URL Resolution**: Automatically switches between the local Electron sidecar (port 10824) and the web server origin [chat2db-client/src/service/base.ts:46-54]().
*   **Interceptors**: Injects the `Chat2db` token into headers for authentication and handles `NEED_LOGGED_IN` error codes by redirecting to `/login` [chat2db-client/src/service/base.ts:95-126]().
*   **Error Handling**: Centralized toast notifications for API failures [chat2db-client/src/service/base.ts:193-207]().

For details, see [Service Layer & API Client](#2.4).

### System Entity Mapping

This diagram maps high-level frontend concepts to their corresponding code entities.

```mermaid
graph LR
    subgraph "Logical Concept"
        LC1["API Request Pipeline"]
        LC2["Navigation State"]
        LC3["App Settings"]
        LC4["UI Theme"]
    end

    subgraph "Code Entity"
        CE1["createRequest() in base.ts"]
        CE2["useMainStore in main.ts"]
        CE3["useSettingStore in setting.ts"]
        CE4["GlobalLayout & global.less"]
    end

    LC1 <--> CE1
    LC2 <--> CE2
    LC3 <--> CE3
    LC4 <--> CE4
```
**Sources:** [chat2db-client/src/service/base.ts:128](), [chat2db-client/src/pages/main/store/main.ts](), [chat2db-client/src/store/setting.ts](), [chat2db-client/src/styles/global.less:1-3]()

---

# Page: Electron Desktop Shell

# Electron Desktop Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_test.yml](.github/workflows/release_test.yml)
- [.github/workflows/release_test_2.yml](.github/workflows/release_test_2.yml)
- [chat2db-client/.umirc.prod.desktop.ts](chat2db-client/.umirc.prod.desktop.ts)
- [chat2db-client/.umirc.prod.ts](chat2db-client/.umirc.prod.ts)
- [chat2db-client/.umirc.ts](chat2db-client/.umirc.ts)
- [chat2db-client/package.json](chat2db-client/package.json)
- [chat2db-client/src/components/Iconfont/index.less](chat2db-client/src/components/Iconfont/index.less)
- [chat2db-client/src/components/Iconfont/index.tsx](chat2db-client/src/components/Iconfont/index.tsx)
- [chat2db-client/src/constants/chat.ts](chat2db-client/src/constants/chat.ts)
- [chat2db-client/src/main/index.js](chat2db-client/src/main/index.js)
- [chat2db-client/src/main/menu.js](chat2db-client/src/main/menu.js)
- [chat2db-client/src/main/preload.js](chat2db-client/src/main/preload.js)
- [chat2db-client/src/main/utils.js](chat2db-client/src/main/utils.js)
- [chat2db-client/typings.d.ts](chat2db-client/typings.d.ts)
- [chat2db-client/yarn.lock](chat2db-client/yarn.lock)

</details>



The Chat2DB desktop application is built using Electron, which serves as a shell wrapping the React-based web frontend. It manages the application lifecycle, provides access to native OS features via an Inter-Process Communication (IPC) bridge, and manages a Java sidecar process that runs the core database engine and AI logic.

## 1. Main Process & Window Management

The Electron main process entry point is defined in `chat2db-client/src/main/main.js` (aliased via `package.json`). The primary logic for window creation and lifecycle resides in `chat2db-client/src/main/index.js`.

### Key Responsibilities
*   **Window Creation**: Uses `BrowserWindow` to instantiate the UI shell with specific `webPreferences` including `preload` scripts and `contextIsolation` [chat2db-client/src/main/index.js:20-35]().
*   **State Persistence**: Uses a `store` module to save and restore window dimensions and positions across sessions [chat2db-client/src/main/index.js:18-54]().
*   **Resource Loading**: The `loadMainResource` utility determines whether to load the frontend from a local `dist/index.html` (production) or a development server [chat2db-client/src/main/index.js:41-41]().

### Process Flow: Startup and Initialization
The following diagram illustrates the sequence from Electron launch to the UI being ready.

**Desktop Shell Initialization Flow**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "Main Process (index.js)"
    participant Java as "Java Sidecar (Spring Boot)"
    participant Renderer as "Renderer Process (UI)"

    OS->>Main: app.on('ready')
    Main->>Main: createWindow()
    Main->>Main: registerAppMenu()
    Main->>Renderer: Load index.html
    Renderer->>Main: IPC: startServerForSpawn
    Main->>Java: spawn(java -jar chat2db-server.jar)
    Java-->>Renderer: Log "Started Application"
    Renderer->>Renderer: Set Base URL to localhost:10821
```
Sources: [chat2db-client/src/main/index.js:67-71](), [chat2db-client/src/main/preload.js:8-45]().

## 2. Java Sidecar Management

Chat2DB Desktop operates in a "Sidecar" architecture. The Electron process is responsible for spawning and managing the lifecycle of the Spring Boot backend (`chat2db-server-start.jar`).

### Spawning the Backend
The backend is launched via the `child_process.spawn` method within the `startServerForSpawn` function [chat2db-client/src/main/preload.js:8-30](). It passes critical JVM arguments to configure the server for desktop mode:
*   `-Dchat2db.mode=DESKTOP`: Instructs the Spring Boot app to run in local desktop mode [chat2db-client/src/main/preload.js:23-23]().
*   `-Dspring.profiles.active`: Sets the profile to `release` or `test` based on the product name [chat2db-client/src/main/preload.js:21-21]().
*   `-Dserver.address=127.0.0.1`: Restricts the backend to the loopback interface for security [chat2db-client/src/main/preload.js:22-22]().

### Graceful Shutdown
When the Electron app receives a `before-quit` event, it attempts to notify the Java backend to shut down cleanly by sending a POST request to the `/api/system/stop` endpoint [chat2db-client/src/main/index.js:94-107]().

Sources: [chat2db-client/src/main/preload.js:19-30](), [chat2db-client/src/main/index.js:94-107]().

## 3. IPC Bridge (`electronApi`)

The communication between the React frontend (Renderer) and the Node.js Main process is strictly governed by a `contextBridge` defined in the preload script. This exposes a global `window.electronApi` object to the web application.

| Function | IPC Channel | Description |
| :--- | :--- | :--- |
| `startServerForSpawn` | N/A (Direct Spawn) | Locates bundled JRE and JAR to launch the backend [chat2db-client/src/main/preload.js:8-30](). |
| `quitApp` | `quit-app` | Triggers `app.relaunch()` and `app.quit()` [chat2db-client/src/main/index.js:116-119](). |
| `setBaseURL` | `set-base-url` | Updates the backend URL reference in the Main process [chat2db-client/src/main/index.js:134-136](). |
| `setMaximize` | `set-maximize` | Toggles between maximized and restored window states [chat2db-client/src/main/index.js:122-128](). |
| `getPlatform` | N/A | Returns OS boolean flags (`isMac`, `isWin`, `isLinux`) [chat2db-client/src/main/preload.js:73-79](). |

**IPC Mapping: Code to Entity**
```mermaid
graph LR
    subgraph Renderer_Space ["Renderer Space (React UI)"]
        UI_Component["UI Component"] -- "calls" --> electronApi["window.electronApi"]
    end

    subgraph Preload_Bridge ["Preload Bridge (preload.js)"]
        electronApi -- "ipcRenderer.send" --> Channel["IPC Channel"]
    end

    subgraph Main_Space ["Main Space (index.js)"]
        Channel -- "ipcMain.on" --> Main_Handler["Main Process Handler"]
        Main_Handler -- "controls" --> BrowserWindow["BrowserWindow Instance"]
    end
```
Sources: [chat2db-client/src/main/preload.js:7-80](), [chat2db-client/src/main/index.js:109-154]().

## 4. Platform-Specific Handling

### Menu Handling
The application menu is handled differently based on the OS:
*   **macOS**: A full native menu bar is registered via `registerAppMenu`, including "About", "Edit", "View", and "Help" (with log file access) [chat2db-client/src/main/menu.js:11-144]().
*   **Windows/Linux**: The native menu is disabled (`Menu.setApplicationMenu(null)`) [chat2db-client/src/main/menu.js:7-9](), as these platforms typically use a custom in-window title bar.

### Bundling and Distribution
The build process (defined in `package.json` and GitHub Actions) bundles a platform-specific Java Runtime Environment (JRE) into the application package.
*   JREs are copied to `chat2db-client/static/jre` during the CI build [.github/workflows/release_test.yml:63-66]().
*   The `electron-builder` configuration ensures that the `dist`, `src/main`, `static`, and `versions` directories are included in the final artifact while excluding `node_modules` [chat2db-client/package.json:97-103]().

**Entity Association: Build to Package**
```mermaid
graph TD
    subgraph Source_Entities ["Source Entities"]
        BE_JAR["chat2db-server-start.jar"]
        FE_Assets["dist/ (Umi Build)"]
        JRE_Bin["static/jre/"]
    end

    subgraph Electron_Builder ["electron-builder (package.json)"]
        Config["build config"]
        Config --> |"asar: false"| Package["Final Executable"]
    end

    BE_JAR --> Config
    FE_Assets --> Config
    JRE_Bin --> Config
```
Sources: [chat2db-client/package.json:90-137](), [.github/workflows/release_test.yml:113-120]().

---

# Page: Routing, Layout & Navigation

# Routing, Layout & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/AppTitleBar/index.less](chat2db-client/src/blocks/AppTitleBar/index.less)
- [chat2db-client/src/blocks/AppTitleBar/index.tsx](chat2db-client/src/blocks/AppTitleBar/index.tsx)
- [chat2db-client/src/blocks/Setting/AiSetting/index.tsx](chat2db-client/src/blocks/Setting/AiSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/index.less](chat2db-client/src/blocks/Setting/index.less)
- [chat2db-client/src/blocks/Setting/index.tsx](chat2db-client/src/blocks/Setting/index.tsx)
- [chat2db-client/src/components/CustomLayout/index.less](chat2db-client/src/components/CustomLayout/index.less)
- [chat2db-client/src/components/CustomLayout/index.tsx](chat2db-client/src/components/CustomLayout/index.tsx)
- [chat2db-client/src/components/Popularize/index.less](chat2db-client/src/components/Popularize/index.less)
- [chat2db-client/src/components/Popularize/index.tsx](chat2db-client/src/components/Popularize/index.tsx)
- [chat2db-client/src/hooks/usePollRequestService.ts](chat2db-client/src/hooks/usePollRequestService.ts)
- [chat2db-client/src/layouts/GlobalLayout/index.less](chat2db-client/src/layouts/GlobalLayout/index.less)
- [chat2db-client/src/layouts/GlobalLayout/index.tsx](chat2db-client/src/layouts/GlobalLayout/index.tsx)
- [chat2db-client/src/layouts/init/init.ts](chat2db-client/src/layouts/init/init.ts)
- [chat2db-client/src/pages/main/dashboard/index.less](chat2db-client/src/pages/main/dashboard/index.less)
- [chat2db-client/src/pages/main/index.less](chat2db-client/src/pages/main/index.less)
- [chat2db-client/src/pages/main/index.tsx](chat2db-client/src/pages/main/index.tsx)
- [chat2db-client/src/service/ai.ts](chat2db-client/src/service/ai.ts)
- [chat2db-client/src/service/base.ts](chat2db-client/src/service/base.ts)
- [chat2db-client/src/service/misc.tsx](chat2db-client/src/service/misc.tsx)
- [chat2db-client/src/service/outside.ts](chat2db-client/src/service/outside.ts)
- [chat2db-client/src/styles/global.less](chat2db-client/src/styles/global.less)
- [chat2db-client/src/theme/custom/light.less](chat2db-client/src/theme/custom/light.less)
- [chat2db-client/src/typings/ai.ts](chat2db-client/src/typings/ai.ts)
- [chat2db-client/src/typings/main.ts](chat2db-client/src/typings/main.ts)
- [chat2db-client/src/utils/file.ts](chat2db-client/src/utils/file.ts)
- [chat2db-client/src/utils/url.ts](chat2db-client/src/utils/url.ts)

</details>



The Chat2DB frontend utilizes **UmiJS** for its routing and layout infrastructure. The application is structured around a central `GlobalLayout` that handles initialization and theme synchronization, leading into a `MainPage` shell that manages navigation between the primary functional modules (Workspace, Dashboard, Connections, and Team).

## Application Shell & Global Layout

The entry point for the UI is governed by `GlobalLayout`. This component is responsible for the foundational state of the application before any specific route is rendered.

### Initialization Flow
1.  **Service Polling**: It uses `usePollRequestService` to check if the backend service is available via `service.testService` [chat2db-client/src/layouts/GlobalLayout/index.tsx:28-30]().
2.  **User Authentication**: Once the service is confirmed, it triggers `queryCurUser()` to fetch the current session's user information [chat2db-client/src/layouts/GlobalLayout/index.tsx:43-47]().
3.  **Theme Synchronization**: It monitors OS-level theme changes and applies the corresponding Ant Design and custom CSS variable themes [chat2db-client/src/layouts/GlobalLayout/index.tsx:49-61]().
4.  **Outlet Rendering**: If the service is healthy and the user is loaded, it renders the `Outlet` component for UmiJS child routes [chat2db-client/src/layouts/GlobalLayout/index.tsx:100]().

### Global Data Flow
The following diagram illustrates the transition from the application boot sequence to the authenticated layout.

**Title: Application Initialization & Routing Sequence**
```mermaid
sequenceDiagram
    participant B as Browser/Electron
    participant GL as GlobalLayout
    participant S as Service Layer
    participant M as MainPage
    
    B->>GL: Mount GlobalLayout
    GL->>S: testService (Polling) [chat2db-client/src/layouts/GlobalLayout/index.tsx:29]
    S-->>GL: Service Status SUCCESS
    GL->>S: queryCurUser() [chat2db-client/src/layouts/GlobalLayout/index.tsx:45]
    S-->>GL: User Object / Token
    GL->>B: Render <Outlet />
    B->>M: Route to / (MainPage)
    M->>S: getConnectionList() [chat2db-client/src/pages/main/index.tsx:104]
```
Sources: [chat2db-client/src/layouts/GlobalLayout/index.tsx:19-109](), [chat2db-client/src/pages/main/index.tsx:102-106]()

---

## MainPage Shell & Navigation

`MainPage` serves as the primary navigation hub. It implements a vertical sidebar on the left and a content area on the right.

### Navigation Items (`INavItem`)
The navigation is defined by `initNavConfig`, which maps keys to specific components and icons [chat2db-client/src/pages/main/index.tsx:38-71]():

| Key | Component | Purpose |
| :--- | :--- | :--- |
| `workspace` | `<Workspace />` | SQL Console and Database Tree |
| `dashboard` | `<Dashboard />` | Data visualization and charts |
| `connections` | `<Connection />` | Database source management |
| `team` | `<Team />` | User and permission management (Admin only) |

### Dynamic Navigation Logic
The `MainPage` dynamically adjusts the sidebar based on user roles and the environment:
*   **Admin Check**: During `handleInitPage`, if `userInfo.admin` is true, the "Team" navigation item is spliced into the config [chat2db-client/src/pages/main/index.tsx:126-145]().
*   **Platform Detection**: In Desktop mode (Electron), the active tab is retrieved from `mainStore`, whereas in Web mode, it is parsed from the URL pathname [chat2db-client/src/pages/main/index.tsx:82-84]().
*   **Lazy Loading**: Components are only rendered if their `isLoad` property is true, which is set the first time a user switches to that tab [chat2db-client/src/pages/main/index.tsx:113-124]().

**Title: Navigation Component Mapping**
```mermaid
graph TD
    subgraph "MainPage Shell [chat2db-client/src/pages/main/index.tsx]"
        A["Sidebar (layoutLeft)"] --> B{"activeNavKey"}
        B -- "workspace" --> C["Workspace Block"]
        B -- "dashboard" --> D["Dashboard Block"]
        B -- "connections" --> E["Connection Block"]
        B -- "team" --> F["Team Block (Admin Only)"]
    end

    subgraph "State Management"
        G["useMainStore"] -- "mainPageActiveTab" --> B
        H["useUserStore"] -- "userInfo.admin" --> F
    end
```
Sources: [chat2db-client/src/pages/main/index.tsx:38-71](), [chat2db-client/src/pages/main/index.tsx:126-145]()

---

## AppTitleBar & Desktop Controls

For the Desktop (Electron) version, the application provides window controls and dynamic header content.

### Window Controls
The `AppTitleBar` (referenced in `MainPage` logic) handles the draggable region and platform-specific styling.
*   **Mac Integration**: On macOS, the `BrandLogo` is hidden from the sidebar because the system traffic lights occupy that space [chat2db-client/src/pages/main/index.tsx:192]().
*   **Draggable Region**: A specific CSS class `.dargBox` with `-webkit-app-region: drag` is used to allow window movement in Electron [chat2db-client/src/pages/main/index.less:25-34]().

### Dynamic Right Component
The `AppTitleBar` can host context-specific components. When the active tab is `workspace`, `MainPage` calls `setAppTitleBarRightComponent(<CustomLayout />)` to inject workspace-specific layout controls into the title bar [chat2db-client/src/pages/main/index.tsx:91-100]().

Sources: [chat2db-client/src/pages/main/index.tsx:91-100](), [chat2db-client/src/pages/main/index.less:25-34]()

---

## Routing & API Interception

The application uses `umi-request` for data fetching, integrated with the routing system to handle session expiration.

### Request Interceptors
The `request.interceptors.request` adds the `Chat2db` token from `localStorage` to every outgoing header [chat2db-client/src/service/base.ts:95-108]().

### Response Interceptors & Redirects
The `request.interceptors.response` monitors for specific error codes:
*   **NEED_LOGGED_IN**: If the backend returns `common.needLoggedIn`, the application automatically invokes `navigate('/login')` to redirect the user [chat2db-client/src/service/base.ts:119-123]().
*   **Desktop Token Persistence**: In the desktop environment, it extracts the `Chat2db` token from response headers and persists it to `localStorage` [chat2db-client/src/service/base.ts:112-117]().

### Base URL Resolution
The `baseURL` is resolved based on the environment [chat2db-client/src/service/base.ts:51-54]():
1.  Checks `localStorage` for `_BaseURL`.
2.  If in Desktop mode (detected via `dist/index.html` path), it uses `http://127.0.0.1:${__APP_PORT__}`.
3.  Otherwise, it defaults to `location.origin`.

Sources: [chat2db-client/src/service/base.ts:35-54](), [chat2db-client/src/service/base.ts:110-126]()

---

# Page: Theming & Internationalization

# Theming & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/.umirc.prod.desktop.ts](chat2db-client/.umirc.prod.desktop.ts)
- [chat2db-client/.umirc.prod.ts](chat2db-client/.umirc.prod.ts)
- [chat2db-client/.umirc.ts](chat2db-client/.umirc.ts)
- [chat2db-client/package.json](chat2db-client/package.json)
- [chat2db-client/src/assets/font/demo.css](chat2db-client/src/assets/font/demo.css)
- [chat2db-client/src/assets/font/demo_index.html](chat2db-client/src/assets/font/demo_index.html)
- [chat2db-client/src/assets/font/iconfont.css](chat2db-client/src/assets/font/iconfont.css)
- [chat2db-client/src/assets/font/iconfont.js](chat2db-client/src/assets/font/iconfont.js)
- [chat2db-client/src/assets/font/iconfont.json](chat2db-client/src/assets/font/iconfont.json)
- [chat2db-client/src/assets/font/iconfont.ttf](chat2db-client/src/assets/font/iconfont.ttf)
- [chat2db-client/src/assets/font/iconfont.woff](chat2db-client/src/assets/font/iconfont.woff)
- [chat2db-client/src/assets/font/iconfont.woff2](chat2db-client/src/assets/font/iconfont.woff2)
- [chat2db-client/src/blocks/Setting/BaseSetting/index.tsx](chat2db-client/src/blocks/Setting/BaseSetting/index.tsx)
- [chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.less](chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.less)
- [chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.tsx](chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.tsx)
- [chat2db-client/src/components/Iconfont/index.less](chat2db-client/src/components/Iconfont/index.less)
- [chat2db-client/src/components/Iconfont/index.tsx](chat2db-client/src/components/Iconfont/index.tsx)
- [chat2db-client/src/components/MonacoEditor/monacoEditorConfig.ts](chat2db-client/src/components/MonacoEditor/monacoEditorConfig.ts)
- [chat2db-client/src/components/MyNotification/index.less](chat2db-client/src/components/MyNotification/index.less)
- [chat2db-client/src/components/MyNotification/index.tsx](chat2db-client/src/components/MyNotification/index.tsx)
- [chat2db-client/src/components/SearchResult/index.less](chat2db-client/src/components/SearchResult/index.less)
- [chat2db-client/src/components/SearchResult/index.tsx](chat2db-client/src/components/SearchResult/index.tsx)
- [chat2db-client/src/constants/theme.ts](chat2db-client/src/constants/theme.ts)
- [chat2db-client/src/hooks/index.ts](chat2db-client/src/hooks/index.ts)
- [chat2db-client/src/hooks/useTheme.ts](chat2db-client/src/hooks/useTheme.ts)
- [chat2db-client/src/i18n/en-us/common.ts](chat2db-client/src/i18n/en-us/common.ts)
- [chat2db-client/src/i18n/index.tsx](chat2db-client/src/i18n/index.tsx)
- [chat2db-client/src/i18n/ja-jp/chat.ts](chat2db-client/src/i18n/ja-jp/chat.ts)
- [chat2db-client/src/i18n/ja-jp/common.ts](chat2db-client/src/i18n/ja-jp/common.ts)
- [chat2db-client/src/i18n/ja-jp/connection.ts](chat2db-client/src/i18n/ja-jp/connection.ts)
- [chat2db-client/src/i18n/ja-jp/dashboard.ts](chat2db-client/src/i18n/ja-jp/dashboard.ts)
- [chat2db-client/src/i18n/ja-jp/editTable.ts](chat2db-client/src/i18n/ja-jp/editTable.ts)
- [chat2db-client/src/i18n/ja-jp/editTableData.ts](chat2db-client/src/i18n/ja-jp/editTableData.ts)
- [chat2db-client/src/i18n/zh-cn/common.ts](chat2db-client/src/i18n/zh-cn/common.ts)
- [chat2db-client/src/layouts/init/registerNotification.ts](chat2db-client/src/layouts/init/registerNotification.ts)
- [chat2db-client/src/pages/main/workspace/components/OperationLine/index.tsx](chat2db-client/src/pages/main/workspace/components/OperationLine/index.tsx)
- [chat2db-client/src/styles/antd.less](chat2db-client/src/styles/antd.less)
- [chat2db-client/src/theme/abandon/demo/light.less](chat2db-client/src/theme/abandon/demo/light.less)
- [chat2db-client/src/theme/background/dark.ts](chat2db-client/src/theme/background/dark.ts)
- [chat2db-client/src/theme/background/darkDimmed.ts](chat2db-client/src/theme/background/darkDimmed.ts)
- [chat2db-client/src/theme/background/light.ts](chat2db-client/src/theme/background/light.ts)
- [chat2db-client/src/theme/custom/darkDimmed.less](chat2db-client/src/theme/custom/darkDimmed.less)
- [chat2db-client/src/theme/index.ts](chat2db-client/src/theme/index.ts)
- [chat2db-client/src/utils/localStorage.ts](chat2db-client/src/utils/localStorage.ts)
- [chat2db-client/typings.d.ts](chat2db-client/typings.d.ts)
- [chat2db-client/yarn.lock](chat2db-client/yarn.lock)

</details>



Chat2DB employs a robust frontend system for managing visual appearance and multi-language support. The architecture leverages CSS variables for dynamic theming and a key-based lookup system for internationalization (i18n).

## Theming System

The theming engine in Chat2DB is designed to support multiple modes—specifically `light`, `dark`, and `darkDimmed`. It operates by injecting a set of CSS variables into the document root, which are then consumed by Less files and styled-components throughout the application.

### Theme Variables & Injection

Themes are defined as collections of color values and background configurations. The system uses a centralized management approach where specific themes are mapped to constants.

*   **Supported Themes**: Defined in `chat2db-client/src/constants/theme.ts`().
*   **Theme Definitions**: Individual theme values are stored in `chat2db-client/src/theme/background/` (e.g., `light.ts`, `dark.ts`, `darkDimmed.ts`).
*   **Injection Mechanism**: The application uses a custom hook or utility (often associated with `useTheme`) to apply these variables. CSS variables like `--color-primary`, `--color-hover-bg`, and `--color-error-text` are frequently used in component stylesheets [chat2db-client/src/components/Iconfont/index.less:16-18](), [chat2db-client/src/components/MyNotification/index.less:9-9]().

### Ant Design Overrides

Chat2DB uses Ant Design (v5) as its primary UI library [chat2db-client/package.json:32-32](). To ensure consistency with the custom theming system, global overrides are applied via `chat2db-client/src/styles/antd.less`(). This file bridges the gap between Ant Design's internal design tokens and Chat2DB's CSS variables.

### Theming Data Flow

The following diagram illustrates how theme settings flow from user selection to the UI components.

**Theme Resolution Pipeline**

```mermaid
graph TD
    subgraph "Storage Space"
        LocalStorage["localStorage ('theme')"]
    end

    subgraph "Logic Space"
        useTheme["useTheme Hook"]
        injectThemeVar["injectThemeVar Utility"]
    end

    subgraph "Style Space"
        ThemeDefinitions["Theme Definitions (light.ts, dark.ts, darkDimmed.ts)"]
        CSSVars[":root { --color-primary... }"]
        AntdLess["antd.less Overrides"]
        CompLess["Component .less Files"]
    end

    LocalStorage --> useTheme
    useTheme --> injectThemeVar
    ThemeDefinitions --> injectThemeVar
    injectThemeVar --> CSSVars
    CSSVars --> AntdLess
    CSSVars --> CompLess
```

**Sources:** [chat2db-client/src/constants/theme.ts](), [chat2db-client/src/theme/index.ts](), [chat2db-client/src/hooks/useTheme.ts](), [chat2db-client/src/styles/antd.less]().

---

## Internationalization (i18n)

Chat2DB supports four primary locales: English (`en-US`), Simplified Chinese (`zh-CN`), Japanese (`ja-JP`), and Turkish (`tr-TR`).

### Implementation Details

The i18n system uses a key-based translation mechanism. Language files are organized by locale and module (e.g., `common`, `connection`, `chat`).

*   **Translation Files**: Located in `chat2db-client/src/i18n/{locale}/`. For example:
    *   English: `chat2db-client/src/i18n/en-us/common.ts` [chat2db-client/src/i18n/en-us/common.ts:1-123]()
    *   Chinese: `chat2db-client/src/i18n/zh-cn/common.ts` [chat2db-client/src/i18n/zh-cn/common.ts:1-123]()
*   **The `i18n` Function**: Components import the `i18n` utility to perform lookups.
    *   Example usage in `SearchResult`: `i18n('common.text.noData')` [chat2db-client/src/components/SearchResult/index.tsx:229-229]().
    *   The function supports dynamic placeholders, such as `{1}` for variable injection [chat2db-client/src/i18n/en-us/common.ts:94-94]().

### Localization Data Flow

**Translation Lookup Flow**

```mermaid
graph LR
    subgraph "Component Space"
        UI["React Component (e.g. SearchResult)"]
        I18N_Call["i18n('common.text.executionResult', index)"]
    end

    subgraph "i18n Engine"
        I18N_Index["i18n/index.tsx"]
        LocaleDetector["Locale Detector (localStorage 'lang')"]
    end

    subgraph "Dictionary Space"
        EN["en-us/common.ts"]
        ZH["zh-cn/common.ts"]
        JA["ja-jp/common.ts"]
    end

    UI --> I18N_Call
    I18N_Call --> I18N_Index
    LocaleDetector --> I18N_Index
    I18N_Index --> EN
    I18N_Index --> ZH
    I18N_Index --> JA
```

**Sources:** [chat2db-client/src/i18n/index.tsx](), [chat2db-client/src/i18n/en-us/common.ts](), [chat2db-client/src/i18n/zh-cn/common.ts](), [chat2db-client/src/components/SearchResult/index.tsx]().

---

## Iconography: The Iconfont Component

Chat2DB utilizes a custom `Iconfont` component to manage icons via a font-face system.

### Configuration
*   **Source**: Icons are hosted on Alibaba's Iconfont platform. In local development, the CSS is injected dynamically via a CDN link [chat2db-client/src/components/Iconfont/index.tsx:7-21]().
*   **Production**: For production builds, the fonts are bundled locally from `chat2db-client/src/assets/font/` [chat2db-client/src/components/Iconfont/index.less:1-5]().

### Usage
The `Iconfont` component accepts a `code` prop representing the unicode of the icon and supports optional "box" styling for buttons.

| Prop | Type | Description |
| :--- | :--- | :--- |
| `code` | `string` | The unicode hex string (e.g., `\ue605`) [chat2db-client/src/components/Iconfont/index.tsx:24-24]() |
| `size` | `number` | Font size, defaults to 14px [chat2db-client/src/components/Iconfont/index.tsx:35-35]() |
| `box` | `boolean` | If true, wraps the icon in a styled `div` container [chat2db-client/src/components/Iconfont/index.tsx:36-48]() |
| `active` | `boolean` | Applies active styling (primary color) [chat2db-client/src/components/Iconfont/index.tsx:45-45]() |

**Sources:** [chat2db-client/src/components/Iconfont/index.tsx](), [chat2db-client/src/components/Iconfont/index.less]().

---

## Configuration Persistence

Theme and language preferences are persisted in `localStorage` to ensure a consistent user experience across sessions.

1.  **Initialization**: During the application bootstrap (Layout initialization), the system reads the stored values.
2.  **Version Control**: Chat2DB includes a script in `.umirc.ts` to clear `localStorage` if the internal versioning (e.g., `v4`) changes, preventing stale configuration issues [chat2db-client/.umirc.ts:82-85]().
3.  **Settings UI**: Users modify these settings through the `BaseSetting` block, which triggers updates to both `localStorage` and the application state [chat2db-client/src/blocks/Setting/BaseSetting/index.tsx]().

**Sources:** [chat2db-client/.umirc.ts](), [chat2db-client/src/utils/localStorage.ts](), [chat2db-client/src/blocks/Setting/BaseSetting/index.tsx]().

---

# Page: Service Layer & API Client

# Service Layer & API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/.vscode/settings.json](chat2db-client/.vscode/settings.json)
- [chat2db-client/src/blocks/Setting/AiSetting/index.tsx](chat2db-client/src/blocks/Setting/AiSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/index.less](chat2db-client/src/blocks/Setting/index.less)
- [chat2db-client/src/blocks/Setting/index.tsx](chat2db-client/src/blocks/Setting/index.tsx)
- [chat2db-client/src/components/ExecuteSQL/index.tsx](chat2db-client/src/components/ExecuteSQL/index.tsx)
- [chat2db-client/src/components/Loading/Loading/index.tsx](chat2db-client/src/components/Loading/Loading/index.tsx)
- [chat2db-client/src/components/Loading/LoadingLiquid/index.tsx](chat2db-client/src/components/Loading/LoadingLiquid/index.tsx)
- [chat2db-client/src/components/Output/index.less](chat2db-client/src/components/Output/index.less)
- [chat2db-client/src/components/Output/index.tsx](chat2db-client/src/components/Output/index.tsx)
- [chat2db-client/src/components/Popularize/index.less](chat2db-client/src/components/Popularize/index.less)
- [chat2db-client/src/components/Popularize/index.tsx](chat2db-client/src/components/Popularize/index.tsx)
- [chat2db-client/src/components/UploadDriver/index.tsx](chat2db-client/src/components/UploadDriver/index.tsx)
- [chat2db-client/src/constants/common.ts](chat2db-client/src/constants/common.ts)
- [chat2db-client/src/constants/index.ts](chat2db-client/src/constants/index.ts)
- [chat2db-client/src/i18n/en-us/connection.ts](chat2db-client/src/i18n/en-us/connection.ts)
- [chat2db-client/src/i18n/zh-cn/connection.ts](chat2db-client/src/i18n/zh-cn/connection.ts)
- [chat2db-client/src/pages/demo/index.tsx](chat2db-client/src/pages/demo/index.tsx)
- [chat2db-client/src/pages/main/connection/index.less](chat2db-client/src/pages/main/connection/index.less)
- [chat2db-client/src/pages/main/connection/index.tsx](chat2db-client/src/pages/main/connection/index.tsx)
- [chat2db-client/src/pages/main/dashboard/index.less](chat2db-client/src/pages/main/dashboard/index.less)
- [chat2db-client/src/pages/main/index.less](chat2db-client/src/pages/main/index.less)
- [chat2db-client/src/pages/main/index.tsx](chat2db-client/src/pages/main/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.less](chat2db-client/src/pages/main/workspace/components/SaveList/index.less)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx](chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.less](chat2db-client/src/pages/main/workspace/components/TableList/index.less)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx](chat2db-client/src/pages/main/workspace/components/TableList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.tsx)
- [chat2db-client/src/pages/main/workspace/index.less](chat2db-client/src/pages/main/workspace/index.less)
- [chat2db-client/src/pages/main/workspace/index.tsx](chat2db-client/src/pages/main/workspace/index.tsx)
- [chat2db-client/src/service/ai.ts](chat2db-client/src/service/ai.ts)
- [chat2db-client/src/service/base.ts](chat2db-client/src/service/base.ts)
- [chat2db-client/src/service/connection.ts](chat2db-client/src/service/connection.ts)
- [chat2db-client/src/service/history.ts](chat2db-client/src/service/history.ts)
- [chat2db-client/src/service/outside.ts](chat2db-client/src/service/outside.ts)
- [chat2db-client/src/service/sql.ts](chat2db-client/src/service/sql.ts)
- [chat2db-client/src/styles/global.less](chat2db-client/src/styles/global.less)
- [chat2db-client/src/theme/custom/light.less](chat2db-client/src/theme/custom/light.less)
- [chat2db-client/src/typings/ai.ts](chat2db-client/src/typings/ai.ts)
- [chat2db-client/src/typings/connection.ts](chat2db-client/src/typings/connection.ts)
- [chat2db-client/src/typings/index.ts](chat2db-client/src/typings/index.ts)
- [chat2db-client/src/typings/main.ts](chat2db-client/src/typings/main.ts)

</details>



The Service Layer in Chat2DB provides a unified interface for the frontend to communicate with the backend server. It encapsulates the complexities of request factory creation, environment-based URL resolution, authentication token management, and global error handling.

## Request Factory and Base Configuration

The core of the service layer is the `createRequest` factory function defined in `chat2db-client/src/service/base.ts`. This factory wraps `umi-request` to provide a consistent calling pattern across the application.

### Base URL Resolution
The application dynamically determines the API base URL based on the execution environment (Desktop vs. Web):
*   **Desktop Mode**: Resolves to `http://127.0.0.1:${__APP_PORT__}` (defaults to 10824) [chat2db-client/src/service/base.ts:46-46]().
*   **Web Mode**: Resolves to `location.origin` [chat2db-client/src/service/base.ts:49-49]().
*   **Override**: Users can manually override the base URL via `localStorage.getItem('_BaseURL')` [chat2db-client/src/service/base.ts:53-54]().

### Interceptors and Token Injection
The request pipeline includes two critical interceptors:
1.  **Request Interceptor**: Injects the `Chat2db` token from `localStorage` into the HTTP headers for every outgoing request [chat2db-client/src/service/base.ts:102-104]().
2.  **Response Interceptor**: 
    *   In desktop mode, it extracts the `Chat2db` token from response headers and persists it to `localStorage` [chat2db-client/src/service/base.ts:112-117]().
    *   Detects the `NEED_LOGGED_IN` error code and triggers a redirect to the `/login` route [chat2db-client/src/service/base.ts:119-123]().

### Request Lifecycle Diagram
This diagram shows how a call from a UI component flows through the service layer to the backend.

**API Request Data Flow**
```mermaid
sequenceDiagram
    participant UI as "UI Component (e.g., TableList)"
    participant Service as "Service Module (sql.ts)"
    participant Base as "createRequest (base.ts)"
    participant Interceptor as "Umi Interceptors"
    participant Server as "Backend API"

    UI->>Service: getTableList(params)
    Service->>Base: invoke request function
    Base->>Interceptor: Request Interceptor (Inject Token)
    Interceptor->>Server: HTTP GET /api/rdb/table/list
    Server-->>Interceptor: HTTP Response (JSON + Header Token)
    Interceptor->>Base: Response Interceptor (Check Login/Update Token)
    Base-->>UI: resolve(data)
```
Sources: [chat2db-client/src/service/base.ts:95-126](), [chat2db-client/src/service/sql.ts:48-48]()

## Key Service Modules

The service layer is organized into domain-specific modules. Each module uses `createRequest` to define its endpoints.

| Module | Purpose | Key Functions / Endpoints |
| :--- | :--- | :--- |
| `sql.ts` | RDB metadata and SQL execution | `executeSql`, `getTableList`, `getDatabaseSchemaList`, `sqlFormat` |
| `connection.ts` | Database connection management | `getList`, `getDetails`, `save`, `test`, `clone` |
| `ai.ts` | AI configuration and usage | `getRemainingUse`, `getLoginQrCode`, `getLoginStatus` |
| `config.ts` | System-wide settings | `getAiSystemConfig`, `getSystemConfig`, `getLatestVersion` |
| `history.ts` | SQL execution history | `getHistoryList`, `createHistory` |

Sources: [chat2db-client/src/service/sql.ts:1-252](), [chat2db-client/src/service/ai.ts:1-17](), [chat2db-client/src/service/connection.ts:1-10]()

## Implementation Details

### createRequest Factory
The factory supports dynamic URL path parameters using a colon syntax (e.g., `/api/:id`). It automatically extracts matching keys from the `params` object to populate the URL [chat2db-client/src/service/base.ts:149-160]().

### Error Handling Pipeline
Errors are handled at two levels:
1.  **Global Level**: The `errorHandler` function maps HTTP status codes (404, 500, etc.) to user-friendly messages [chat2db-client/src/service/base.ts:17-33]().
2.  **Business Level**: If `success` is false in the response body, the service triggers `window._notificationApi` to display a detailed error modal containing the `errorCode`, `errorMessage`, and a `solutionLink` if available [chat2db-client/src/service/base.ts:192-207]().

### Code-to-Entity Mapping: AI Service
The following diagram bridges the "Natural Language" concept of AI configuration to the specific code entities.

**AI Service Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Config["AI Provider Configuration"]
        NL_Usage["Usage Quota"]
    end

    subgraph "Code Entity Space (ai.ts / config.ts)"
        Service_AI["ai.ts"]
        Service_Config["config.ts"]
        
        Service_AI -->|getRemainingUse| API_Quota["/api/ai/config/remaininguses"]
        Service_Config -->|getAiSystemConfig| API_AI_Config["/api/config/ai"]
        
        API_Quota -.-> NL_Usage
        API_AI_Config -.-> NL_Config
    end
```
Sources: [chat2db-client/src/service/ai.ts:4-6](), [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:48-51]()

### Code-to-Entity Mapping: SQL Execution
Mapping the workspace UI interactions to the underlying service calls.

**SQL Workspace Service Mapping**
```mermaid
graph LR
    subgraph "UI Component Space"
        TableList["TableList Component"]
        Console["ConsoleEditor"]
    end

    subgraph "Service Layer (sql.ts)"
        Req_Table["getTableList"]
        Req_Exec["executeSql"]
    end

    subgraph "Backend Route Space"
        Route_Table["/api/rdb/table/list"]
        Route_Exec["/api/rdb/dml/execute"]
    end

    TableList --> Req_Table
    Console --> Req_Exec
    Req_Table --> Route_Table
    Req_Exec --> Route_Exec
```
Sources: [chat2db-client/src/service/sql.ts:48-50](), [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:34-44]()

---

# Page: Workspace UI

# Workspace UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx](chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx)
- [chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts](chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts)
- [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts](chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts)
- [chat2db-client/src/blocks/Tree/index.tsx](chat2db-client/src/blocks/Tree/index.tsx)
- [chat2db-client/src/blocks/Tree/treeConfig.tsx](chat2db-client/src/blocks/Tree/treeConfig.tsx)
- [chat2db-client/src/components/DraggableContainer/index.tsx](chat2db-client/src/components/DraggableContainer/index.tsx)
- [chat2db-client/src/components/Tabs/index.less](chat2db-client/src/components/Tabs/index.less)
- [chat2db-client/src/components/Tabs/index.tsx](chat2db-client/src/components/Tabs/index.tsx)
- [chat2db-client/src/constants/tree.ts](chat2db-client/src/constants/tree.ts)
- [chat2db-client/src/constants/workspace.ts](chat2db-client/src/constants/workspace.ts)
- [chat2db-client/src/i18n/en-us/workspace.ts](chat2db-client/src/i18n/en-us/workspace.ts)
- [chat2db-client/src/i18n/ja-jp/workspace.ts](chat2db-client/src/i18n/ja-jp/workspace.ts)
- [chat2db-client/src/i18n/tr-tr/workspace.ts](chat2db-client/src/i18n/tr-tr/workspace.ts)
- [chat2db-client/src/i18n/zh-cn/workspace.ts](chat2db-client/src/i18n/zh-cn/workspace.ts)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx)
- [chat2db-client/src/pages/main/workspace/store/console.ts](chat2db-client/src/pages/main/workspace/store/console.ts)
- [chat2db-client/src/typings/common.ts](chat2db-client/src/typings/common.ts)
- [chat2db-client/src/typings/tree.ts](chat2db-client/src/typings/tree.ts)

</details>



The Workspace UI is the central hub of Chat2DB, providing a multi-tab environment for database exploration, SQL execution, and object management. It is designed with a classic IDE layout: a hierarchical navigation tree on the left and a flexible, tabbed editor/result area on the right.

## Workspace Layout Overview

The workspace is primarily composed of two main containers: `WorkspaceLeft` and `WorkspaceRight`. These components coordinate through the `useWorkspaceStore` to manage state such as the active connection, open tabs, and panel dimensions.

### Workspace Structure Diagram

This diagram illustrates the relationship between the high-level layout components and the state management layer.

```mermaid
graph TD
    subgraph "Workspace Container"
        WL["WorkspaceLeft [pages/main/workspace/components/WorkspaceLeft]"]
        WR["WorkspaceRight [pages/main/workspace/components/WorkspaceRight]"]
    end

    subgraph "Left Sidebar"
        WLH["WorkspaceLeftHeader"]
        TL["TableList [pages/main/workspace/components/TableList]"]
        Tree["Tree Block [blocks/Tree]"]
    end

    subgraph "Right Content Area"
        WT["WorkspaceTabs [pages/main/workspace/components/WorkspaceTabs]"]
        DC["DraggableContainer [components/DraggableContainer]"]
        WEB["WorkspaceExtendBody"]
        WEN["WorkspaceExtendNav"]
    end

    WL --> WLH
    WL --> TL
    TL --> Tree
    
    WR --> DC
    DC --> WT
    DC --> WEB
    WR --> WEN

    WT -- "manages" --> Console["SQLExecute"]
    WT -- "manages" --> Editor["DatabaseTableEditor"]
    
    Store["useWorkspaceStore [pages/main/workspace/store]"] -- "syncs state" --> WL
    Store -- "syncs state" --> WR
```
**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx:12-47](), [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx:13-51]()

---

## Component Breakdown

### Database Object Tree & Navigation
The left sidebar (`WorkspaceLeft`) serves as the entry point for database interaction. If no connections exist, it prompts the user to create one. Once a connection is active, it renders the `TableList` which wraps the core `Tree` component. The `Tree` component handles hierarchical display of tables, views, procedures, and other metadata.

For details, see [Database Object Tree & Navigation](#3.1).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx:23-43](), [chat2db-client/src/blocks/Tree/index.tsx:110-204]()

### SQL Console Editor
The primary workspace activity occurs within the `SQLExecute` component, which is rendered inside the right-hand tabs. This component integrates the `ConsoleEditor` (powered by Monaco Editor) for writing SQL. It includes an `OperationLine` for execution controls and a `ChatInput` for AI-driven SQL generation.

For details, see [SQL Console Editor](#3.2).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:168-188]()

### Query Results & Data Grid
Directly beneath the SQL editor (or as a full-screen tab), the `SearchResult` component displays execution outputs. It utilizes a high-performance data grid to handle large result sets and supports inline editing through the `useCurdTableData` hook.

For details, see [Query Results & Data Grid](#3.3).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:223-234](), [chat2db-client/src/i18n/en-us/workspace.ts:24-29]()

### Workspace Tabs & Layout Components
The `WorkspaceTabs` component manages the lifecycle of different tab types (Console, Table Editor, Sequence Editor). It uses a custom `Tabs` component that supports context menus (Close Others, Close All), draggable resizing via `DraggableContainer`, and persistence of open consoles through the `historyService`.

For details, see [Workspace Tabs & Layout Components](#3.4).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:100-127](), [chat2db-client/src/components/Tabs/index.tsx:183-205]()

### Table & Sequence Editors
Beyond raw SQL, the workspace provides visual editors for DDL operations. The `DatabaseTableEditor` and `SequenceEditor` allow users to modify schemas through a GUI, which then generates the appropriate diff-based SQL for execution.

For details, see [Table & Sequence Editors](#3.5).

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:190-220]()

---

## Workspace State Management

The workspace relies on `useWorkspaceStore` and `useTreeStore` to maintain the environment state.

| State Key | Purpose | Defined In |
| :--- | :--- | :--- |
| `workspaceTabList` | List of currently open tabs (Consoles, Editors) | [chat2db-client/src/pages/main/workspace/store/console.ts:13]() |
| `activeConsoleId` | The ID of the currently focused tab | [chat2db-client/src/pages/main/workspace/store/console.ts:12]() |
| `focusTreeNode` | Metadata of the currently selected node in the tree | [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:87-87]() |
| `panelRightWidth` | Width of the right extension panel | [chat2db-client/src/pages/main/workspace/store/config.ts]() |

### Code-to-UI Entity Mapping

This diagram maps specific code symbols to their visual representation in the Workspace UI.

```mermaid
graph LR
    subgraph "Code Entity Space"
        IWT["IWorkspaceTab [typings/workspace.ts]"]
        HSC["historyService.createConsole [service/history.ts]"]
        TC["treeConfig [blocks/Tree/treeConfig.tsx]"]
        CC["createConsole [workspace/store/console.ts]"]
    end

    subgraph "UI Space"
        TabItem["Tab Label & Icon"]
        EditorArea["Monaco Editor Instance"]
        TreeNodes["Database/Table Tree Nodes"]
        NewTabBtn["'+' Button in Tabs"]
    end

    IWT -- "defines data for" --> TabItem
    HSC -- "persists" --> EditorArea
    TC -- "configures icons/actions for" --> TreeNodes
    CC -- "invoked by" --> NewTabBtn
```
**Sources:** [chat2db-client/src/pages/main/workspace/store/console.ts:57-97](), [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:53-72](), [chat2db-client/src/blocks/Tree/treeConfig.tsx:8-8]()

---

# Page: Database Object Tree & Navigation

# Database Object Tree & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/.vscode/settings.json](chat2db-client/.vscode/settings.json)
- [chat2db-client/src/blocks/CreateConnection/index.less](chat2db-client/src/blocks/CreateConnection/index.less)
- [chat2db-client/src/blocks/CreateConnection/index.tsx](chat2db-client/src/blocks/CreateConnection/index.tsx)
- [chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx](chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx)
- [chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts](chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts)
- [chat2db-client/src/blocks/Tree/functions/refresh.ts](chat2db-client/src/blocks/Tree/functions/refresh.ts)
- [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts](chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts)
- [chat2db-client/src/blocks/Tree/hooks/useTreeNodeFocus.ts](chat2db-client/src/blocks/Tree/hooks/useTreeNodeFocus.ts)
- [chat2db-client/src/blocks/Tree/index.tsx](chat2db-client/src/blocks/Tree/index.tsx)
- [chat2db-client/src/blocks/Tree/treeConfig.tsx](chat2db-client/src/blocks/Tree/treeConfig.tsx)
- [chat2db-client/src/components/ExecuteSQL/index.tsx](chat2db-client/src/components/ExecuteSQL/index.tsx)
- [chat2db-client/src/components/ImportBlock/index.tsx](chat2db-client/src/components/ImportBlock/index.tsx)
- [chat2db-client/src/components/ImportConnection/index.tsx](chat2db-client/src/components/ImportConnection/index.tsx)
- [chat2db-client/src/constants/tree.ts](chat2db-client/src/constants/tree.ts)
- [chat2db-client/src/constants/workspace.ts](chat2db-client/src/constants/workspace.ts)
- [chat2db-client/src/i18n/en-us/workspace.ts](chat2db-client/src/i18n/en-us/workspace.ts)
- [chat2db-client/src/i18n/ja-jp/workspace.ts](chat2db-client/src/i18n/ja-jp/workspace.ts)
- [chat2db-client/src/i18n/tr-tr/workspace.ts](chat2db-client/src/i18n/tr-tr/workspace.ts)
- [chat2db-client/src/i18n/zh-cn/workspace.ts](chat2db-client/src/i18n/zh-cn/workspace.ts)
- [chat2db-client/src/pages/demo/index.tsx](chat2db-client/src/pages/demo/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.less](chat2db-client/src/pages/main/workspace/components/SaveList/index.less)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx](chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.less](chat2db-client/src/pages/main/workspace/components/TableList/index.less)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx](chat2db-client/src/pages/main/workspace/components/TableList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx)
- [chat2db-client/src/pages/main/workspace/store/console.ts](chat2db-client/src/pages/main/workspace/store/console.ts)
- [chat2db-client/src/service/sql.ts](chat2db-client/src/service/sql.ts)
- [chat2db-client/src/typings/tree.ts](chat2db-client/src/typings/tree.ts)

</details>



The Database Object Tree is the primary navigation mechanism in the Chat2DB Workspace. It provides a hierarchical view of database resources, including data sources, databases, schemas, and specific objects like tables, views, functions, and procedures.

## Tree Component Architecture

The Tree is implemented as a high-performance virtualized list to handle large schemas with thousands of tables without UI degradation [chat2db-client/src/blocks/Tree/index.tsx:107-126](). It uses a configuration-driven approach where the behavior and appearance of each node are determined by its `treeNodeType`.

### Core Data Flow
The tree state is managed via `treeData` (the hierarchical structure) and `smoothTreeData` (a flattened list for virtual rendering) [chat2db-client/src/blocks/Tree/index.tsx:112-116]().

1.  **Initialization**: The `TableList` component triggers the initial data fetch based on the current connection's capabilities (whether it supports multiple databases or starts at the schema level) [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:27-51]().
2.  **Expansion**: When a node is expanded, the `loadData` function identifies the `treeNodeConfig` for that node type and calls its `getChildren` provider [chat2db-client/src/blocks/Tree/index.tsx:213-222]().
3.  **Rendering**: The `smoothTree` utility flattens the hierarchy into a linear array [chat2db-client/src/blocks/Tree/index.tsx:40-52](), which is then sliced based on the `scrollTop` to render only visible nodes [chat2db-client/src/blocks/Tree/index.tsx:160-165]().

### Tree Navigation Logic
Title: Tree Expansion and Data Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User clicks Expand Icon"]
    end

    subgraph "Code Entity Space"
        TreeNode["TreeNode Component"]
        LoadData["loadData()"]
        TreeConfig["treeConfig[TreeNodeType]"]
        SQLService["sqlService (API Call)"]
        InsertData["insertData()"]
    end

    User -->|"onClick"| TreeNode
    TreeNode -->|"triggers"| LoadData
    LoadData -->|"resolves config"| TreeConfig
    TreeConfig -->|"fetches via"| SQLService
    SQLService -->|"returns ITreeNode[]"| InsertData
    InsertData -->|"updates state"| TreeNode
```
**Sources:** [chat2db-client/src/blocks/Tree/index.tsx:213-230](), [chat2db-client/src/blocks/Tree/treeConfig.tsx:1-50]()

## treeConfig Resolution Logic

The `treeConfig` object is the central registry for tree node behavior. It defines how to fetch children, which icons to display, and what context menu actions are available for every `TreeNodeType` [chat2db-client/src/blocks/Tree/treeConfig.tsx:8-11]().

| Property | Description |
| :--- | :--- |
| `getChildren` | Async function that calls backend services (e.g., `getTableList`, `getDatabaseSchemaList`) [chat2db-client/src/service/sql.ts:48-140](). |
| `operationColumn` | An array of `OperationColumn` enums defining the right-click menu [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:81-85](). |
| `icon` | The icon identifier from the Iconfont library [chat2db-client/src/blocks/Tree/index.tsx:4-8](). |

### Database vs. Schema Resolution
Chat2DB handles the structural difference between database engines (e.g., MySQL's flat database structure vs. PostgreSQL/Oracle's Database-Schema hierarchy) through the `supportDatabase` and `supportSchema` flags in `currentConnectionDetails` [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:32-35]().

**Sources:** [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:25-51](), [chat2db-client/src/blocks/Tree/treeConfig.tsx:1-100]()

## Context Menus & Actions

The context menu is dynamically generated by the `useGetRightClickMenu` hook [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:52-53](). It filters operations based on the specific database type's capabilities defined in `dataSourceFormConfigs` [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:86-106]().

### Common Operations
-   **Create Console**: Opens a new SQL editor tab bound to the selected node's context [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:121-133]().
-   **View DDL**: Fetches and displays the Data Definition Language for the object [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:187-193]().
-   **Pin/Unpin**: Persists a "pinned" status for tables to keep them at the top of the list [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:196-207]().
-   **Delete Table**: Triggers a confirmation workflow before calling `deleteTable` service [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:178-184]().

Title: Context Menu Action Flow
```mermaid
sequenceDiagram
    participant U as User
    participant M as useGetRightClickMenu
    participant S as ConsoleStore
    participant H as HistoryService (Backend)

    U->>M: Right Click on Node
    M->>M: filter operationColumn by DB Type
    M-->>U: Display Dropdown
    U->>M: Select "Create Console"
    M->>S: createConsole(params)
    S->>H: POST /api/history/create
    H-->>S: return consoleId
    S->>S: setWorkspaceTabList()
    S->>S: setActiveConsoleId(consoleId)
```
**Sources:** [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts:121-133](), [chat2db-client/src/pages/main/workspace/store/console.ts:57-97]()

## Tree Node Focus & State Management

The `treeStore` tracks the currently focused node, which is essential for context-aware actions like "New Query" from the global toolbar [chat2db-client/src/blocks/Tree/treeStore.ts:12-13]().

-   **Focus Mechanism**: When a node is clicked, `setFocusId` and `setFocusTreeNode` are updated in the store [chat2db-client/src/blocks/Tree/index.tsx:12-13]().
-   **Search**: The tree supports client-side filtering via `searchTree`. It performs a Depth-First Search (DFS) on the `treeData` and returns a reconstructed tree containing only matching nodes and their ancestors [chat2db-client/src/blocks/Tree/index.tsx:76-105]().

**Sources:** [chat2db-client/src/blocks/Tree/index.tsx:167-175](), [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:87-97]()

## TableList Sidebar

The `TableList` component serves as the container for the navigation tree and the `OperationLine` [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:57-62]().

-   **OperationLine**: Provides the search input and a global refresh button [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:59]().
-   **Data Fetching**: It listens to changes in `currentConnectionDetails` from the `useWorkspaceStore` and reloads the root nodes of the tree whenever the active connection changes [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:53-55]().

**Sources:** [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:1-63](), [chat2db-client/src/pages/main/workspace/store/index.ts:25-30]()

---

# Page: SQL Console Editor

# SQL Console Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/components/CascaderDB/index.less](chat2db-client/src/components/CascaderDB/index.less)
- [chat2db-client/src/components/CascaderDB/index.tsx](chat2db-client/src/components/CascaderDB/index.tsx)
- [chat2db-client/src/components/ConsoleEditor/components/ChatInput/index.tsx](chat2db-client/src/components/ConsoleEditor/components/ChatInput/index.tsx)
- [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.less](chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.less)
- [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx](chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx)
- [chat2db-client/src/components/ConsoleEditor/index.tsx](chat2db-client/src/components/ConsoleEditor/index.tsx)
- [chat2db-client/src/components/MonacoEditor/index.less](chat2db-client/src/components/MonacoEditor/index.less)
- [chat2db-client/src/components/MonacoEditor/index.tsx](chat2db-client/src/components/MonacoEditor/index.tsx)
- [chat2db-client/src/components/ShortcutKey/index.less](chat2db-client/src/components/ShortcutKey/index.less)
- [chat2db-client/src/components/ShortcutKey/index.tsx](chat2db-client/src/components/ShortcutKey/index.tsx)
- [chat2db-client/src/constants/IntelliSense/index.ts](chat2db-client/src/constants/IntelliSense/index.ts)
- [chat2db-client/src/constants/IntelliSense/mysql.ts](chat2db-client/src/constants/IntelliSense/mysql.ts)
- [chat2db-client/src/constants/IntelliSense/oracle.ts](chat2db-client/src/constants/IntelliSense/oracle.ts)
- [chat2db-client/src/constants/IntelliSense/pgsql.ts](chat2db-client/src/constants/IntelliSense/pgsql.ts)
- [chat2db-client/src/constants/IntelliSense/redis.ts](chat2db-client/src/constants/IntelliSense/redis.ts)
- [chat2db-client/src/constants/IntelliSense/sqlserver.ts](chat2db-client/src/constants/IntelliSense/sqlserver.ts)
- [chat2db-client/src/i18n/en-us/index.ts](chat2db-client/src/i18n/en-us/index.ts)
- [chat2db-client/src/i18n/en-us/sqlEditor.ts](chat2db-client/src/i18n/en-us/sqlEditor.ts)
- [chat2db-client/src/i18n/zh-cn/index.ts](chat2db-client/src/i18n/zh-cn/index.ts)
- [chat2db-client/src/i18n/zh-cn/sqlEditor.ts](chat2db-client/src/i18n/zh-cn/sqlEditor.ts)
- [chat2db-client/src/pages/main/workspace/components/SQLExecute/index.tsx](chat2db-client/src/pages/main/workspace/components/SQLExecute/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeftHeader/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceLeftHeader/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeftHeader/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceLeftHeader/index.tsx)
- [chat2db-client/src/pages/main/workspace/functions/shortcutKeyCreateConsole.ts](chat2db-client/src/pages/main/workspace/functions/shortcutKeyCreateConsole.ts)
- [chat2db-client/src/utils/IntelliSense/database.ts](chat2db-client/src/utils/IntelliSense/database.ts)
- [chat2db-client/src/utils/IntelliSense/field.ts](chat2db-client/src/utils/IntelliSense/field.ts)
- [chat2db-client/src/utils/IntelliSense/index.ts](chat2db-client/src/utils/IntelliSense/index.ts)
- [chat2db-client/src/utils/IntelliSense/keyword.ts](chat2db-client/src/utils/IntelliSense/keyword.ts)
- [chat2db-client/src/utils/IntelliSense/table.ts](chat2db-client/src/utils/IntelliSense/table.ts)

</details>



The SQL Console Editor is the central component for SQL authoring and execution within Chat2DB. It integrates the **Monaco Editor** with a custom IntelliSense engine, AI-assisted capabilities, and a database-aware context system.

## Core Components and Integration

The editor is primarily implemented in `ConsoleEditor` [chat2db-client/src/components/ConsoleEditor/index.tsx:83-83](), which wraps a base `MonacoEditor` component [chat2db-client/src/components/MonacoEditor/index.tsx:15-15](). It manages the lifecycle of SQL queries, AI interactions, and the binding between the editor and specific database connections.

### Key Classes and Structures
*   **ConsoleEditor**: The top-level container managing AI chat state, loading states, and editor data persistence [chat2db-client/src/components/ConsoleEditor/index.tsx:83-83]().
*   **SelectBoundInfo**: A toolbar component that allows users to switch the active Data Source, Database, and Schema for the current console [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:41-41]().
*   **OperationLine**: A toolbar providing actions like Execute, Save, and Format [chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.tsx]().
*   **ChatInput**: The interface for natural language to SQL (NL2SQL) conversion [chat2db-client/src/components/ConsoleEditor/components/ChatInput/index.tsx]().

### Component Architecture
The following diagram illustrates the relationship between the UI components and the underlying editor logic.

**Editor Component Hierarchy**
```mermaid
graph TD
    subgraph "ConsoleEditor [ConsoleEditor/index.tsx]"
        A["SelectBoundInfo"] -->|"IBoundInfo context"| B["MonacoEditor"]
        C["OperationLine"] -->|"Trigger Action"| B
        D["ChatInput"] -->|"Inject SQL"| B
        B -->|"SQL Text"| E["SQLExecute"]
    end
    
    subgraph "IntelliSense Engine"
        F["registerIntelliSenseTable"]
        G["registerIntelliSenseField"]
        H["registerIntelliSenseKeyword"]
    end

    A -->|"Triggers"| F
    A -->|"Triggers"| G
    A -->|"Triggers"| H
```
**Sources:** [chat2db-client/src/components/ConsoleEditor/index.tsx:83-115](), [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:41-47]()

---

## IntelliSense and Autocomplete

Chat2DB implements a multi-provider IntelliSense system for the Monaco Editor, supporting keywords, tables, fields, and databases.

### Completion Providers
Providers are registered globally for the `sql` language and are updated dynamically when the `IBoundInfo` (connection context) changes.

| Provider | Purpose | Trigger Characters | Logic |
| :--- | :--- | :--- | :--- |
| **Keyword** | SQL Reserved words and functions | ` `, `(` | Loads dialect-specific keywords (e.g., MySQL, Oracle) from constants [chat2db-client/src/utils/IntelliSense/keyword.ts:47-48](). |
| **Table** | Tables in current schema | ` `, `.` | Filters suggestions based on context (e.g., after `FROM` or `JOIN`) [chat2db-client/src/utils/IntelliSense/table.ts:52-62](). |
| **Field** | Columns for specific tables | ` `, `,`, `.`, `(` | Dynamically fetches fields via `sqlService.getAllFieldByTable` when a table is identified in the query [chat2db-client/src/utils/IntelliSense/field.ts:55-85](). |
| **Database** | Database/Schema names | ` `, `.` | Lists available databases for the current data source [chat2db-client/src/utils/IntelliSense/database.ts:27-31](). |

### Context-Aware Suggestions
The `checkTableContext` and `checkFieldContext` functions analyze the text immediately preceding the cursor to prioritize relevant suggestions. For example, if the text ends with `FROM`, table suggestions are given a higher `sortText` priority (`01` vs `08`) [chat2db-client/src/utils/IntelliSense/table.ts:18-29]().

**IntelliSense Data Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant M as MonacoEditor
    participant S as SelectBoundInfo
    participant P as TableProvider
    participant API as SQL Service

    S->>API: getDatabaseList / getSchemaList
    API-->>S: List of Objects
    S->>P: registerIntelliSenseTable(allTableList)
    U->>M: Types "SELECT * FROM "
    M->>P: provideCompletionItems()
    P->>P: checkTableContext()
    P-->>M: suggestions (Table Names)
```
**Sources:** [chat2db-client/src/utils/IntelliSense/table.ts:52-94](), [chat2db-client/src/utils/IntelliSense/field.ts:55-107](), [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:170-189]()

---

## Selection Context and Bound Info

The `IBoundInfo` object is critical for ensuring SQL is executed against the correct target. It tracks:
*   `dataSourceId`: The unique ID of the connection [chat2db-client/src/typings/index.ts]().
*   `databaseName`: The active database [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:222-229]().
*   `schemaName`: The active schema [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:240-248]().
*   `databaseType`: The dialect (MySQL, PG, etc.) used for syntax highlighting and IntelliSense [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:201-210]().

When a user changes the data source in the `SelectBoundInfo` dropdown, the component triggers `historyService.updateSavedConsole` to persist the new binding for that specific console tab [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:212-218]().

**Sources:** [chat2db-client/src/components/ConsoleEditor/components/SelectBoundInfo/index.tsx:201-248]()

---

## AI-Assisted SQL (NL2SQL)

The `ChatInput` component provides an entry point for AI operations. It supports several prompt types defined in `IPromptType`:
*   `NL_2_SQL`: Converts natural language to a SQL statement [chat2db-client/src/components/ConsoleEditor/index.tsx:37-37]().
*   `SQL_EXPLAIN`: Explains the selected SQL [chat2db-client/src/components/ConsoleEditor/index.tsx:38-38]().
*   `SQL_OPTIMIZER`: Suggests performance improvements [chat2db-client/src/components/ConsoleEditor/index.tsx:39-39]().

### AI Execution Flow
1.  **Prompt Construction**: The editor gathers context, including `tableNames` (if schema synchronization is enabled) and the user's message [chat2db-client/src/components/ConsoleEditor/index.tsx:209-217]().
2.  **Stream Connection**: It establishes an EventSource connection via `connectToEventSource` to handle streaming responses from the AI provider [chat2db-client/src/components/ConsoleEditor/index.tsx:238-242]().
3.  **Editor Injection**: As chunks of SQL arrive, they are injected into the Monaco Editor instance using `editorRef.current.setValue` [chat2db-client/src/components/ConsoleEditor/index.tsx:231-231]().

**Sources:** [chat2db-client/src/components/ConsoleEditor/index.tsx:187-250](), [chat2db-client/src/components/ConsoleEditor/components/ChatInput/index.tsx]()

---

## Shortcut Key Handling

The editor supports several productivity shortcuts, which are platform-aware (handling `Cmd` on macOS and `Ctrl` on Windows/Linux).

| Action | Shortcut (Mac) | Shortcut (Win/Linux) | Implementation |
| :--- | :--- | :--- | :--- |
| **Execute SQL** | `Cmd + R` | `Ctrl + R` | Triggers `onExecuteSQL` [chat2db-client/src/components/ShortcutKey/index.tsx:36-36](). |
| **Save Console** | `Cmd + S` | `Ctrl + S` | Calls `saveConsole` hook [chat2db-client/src/components/ShortcutKey/index.tsx:40-40](). |
| **Create Console** | `Cmd + Shift + L` | `Ctrl + Shift + L` | Calls `handelCreateConsole` [chat2db-client/src/components/ShortcutKey/index.tsx:44-44](). |
| **Text to SQL** | `Enter` | `Enter` | Within the `ChatInput` field [chat2db-client/src/components/ShortcutKey/index.tsx:28-28](). |

**Sources:** [chat2db-client/src/components/ShortcutKey/index.tsx:12-46](), [chat2db-client/src/components/ConsoleEditor/hooks/useSaveEditorData.ts]()

---

# Page: Query Results & Data Grid

# Query Results & Data Grid

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG_CN.md](CHANGELOG_CN.md)
- [chat2db-client/src/components/MyNotification/index.less](chat2db-client/src/components/MyNotification/index.less)
- [chat2db-client/src/components/MyNotification/index.tsx](chat2db-client/src/components/MyNotification/index.tsx)
- [chat2db-client/src/components/Output/index.less](chat2db-client/src/components/Output/index.less)
- [chat2db-client/src/components/Output/index.tsx](chat2db-client/src/components/Output/index.tsx)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.less](chat2db-client/src/components/SearchResult/components/TableBox/index.less)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx](chat2db-client/src/components/SearchResult/components/TableBox/index.tsx)
- [chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts](chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts)
- [chat2db-client/src/components/SearchResult/index.less](chat2db-client/src/components/SearchResult/index.less)
- [chat2db-client/src/components/SearchResult/index.tsx](chat2db-client/src/components/SearchResult/index.tsx)
- [chat2db-client/src/constants/common.ts](chat2db-client/src/constants/common.ts)
- [chat2db-client/src/hooks/index.ts](chat2db-client/src/hooks/index.ts)
- [chat2db-client/src/i18n/en-us/common.ts](chat2db-client/src/i18n/en-us/common.ts)
- [chat2db-client/src/i18n/zh-cn/common.ts](chat2db-client/src/i18n/zh-cn/common.ts)
- [chat2db-client/src/layouts/init/registerNotification.ts](chat2db-client/src/layouts/init/registerNotification.ts)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceExtend/index.tsx)
- [chat2db-client/src/service/history.ts](chat2db-client/src/service/history.ts)
- [chat2db-client/src/styles/antd.less](chat2db-client/src/styles/antd.less)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java)
- [chat2db-server/chat2db-spi/pom.xml](chat2db-server/chat2db-spi/pom.xml)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java)

</details>



The **SearchResult** component and its associated **TableBox** data grid form the core of Chat2DB's data interaction layer. This system handles the asynchronous execution of SQL, the rendering of multi-result sets, and a staged CRUD (Create, Read, Update, Delete) workflow for direct data manipulation.

## SearchResult Lifecycle & Execution

The `SearchResult` component manages the execution state of SQL queries and organizes the resulting data into a tabbed interface.

### SQL Execution Flow
When a query is triggered (either via the `sql` prop or the `handleExecuteSQL` method), the component initializes an `AbortController` to allow for request cancellation [chat2db-client/src/components/SearchResult/index.tsx:60-60](). It supports two primary API paths:
1.  `sqlServer.executeSql`: Standard query execution [chat2db-client/src/components/SearchResult/index.tsx:80-80]().
2.  `sqlServer.viewTable`: Specialized execution for direct table viewing [chat2db-client/src/components/SearchResult/index.tsx:80-80]().

### Multi-Result Management
If a query contains multiple SQL statements, the backend returns an array of results. `SearchResult` maps these into a `Tabs` component [chat2db-client/src/components/SearchResult/index.tsx:217-225](). Each tab displays:
*   **Success State**: A `TableBox` for data-returning queries or an "Affected Rows" count for DML [chat2db-client/src/components/SearchResult/index.tsx:122-142]().
*   **Error State**: A `StateIndicator` displaying the database error message [chat2db-client/src/components/SearchResult/index.tsx:152-158]().

### Execution Control Diagram
This diagram maps the UI interaction to the code entities responsible for the execution lifecycle.

Title: SQL Execution and Abort Lifecycle
```mermaid
graph TD
    subgraph "UI Space (SearchResult)"
        A["User triggers Run"] --> B["handleExecuteSQL(_sql)"]
        C["User clicks Cancel"] --> D["stopExecuteSql()"]
    end

    subgraph "Code Entity Space"
        B --> E["AbortController.current = new AbortController()"]
        B --> F["sqlServer.executeSql(params, { signal })"]
        D --> G["controllerRef.current.abort()"]
        F --> H["setTableLoading(true)"]
        F -- "On Success" --> I["setResultDataList(res)"]
        F -- "Finally" --> J["setTableLoading(false)"]
    end
```
Sources: [chat2db-client/src/components/SearchResult/index.tsx:78-109](), [chat2db-client/src/components/SearchResult/index.tsx:193-197]()

---

## TableBox Data Grid

The `TableBox` component is a wrapper around `ali-react-table`, providing a high-performance grid capable of handling large datasets with virtual scrolling [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:3-3]().

### Key Features
*   **Virtualization**: Uses `BaseTable` from `ali-react-table` for efficient rendering of thousands of rows [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:75-91]().
*   **Staged CRUD**: Edits are tracked in a local state before being committed to the database via the `useCurdTableData` hook [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:44-44]().
*   **Data Transformation**: Raw data lists from the backend are transformed into keyed objects suitable for the grid using `dataListTransformTableData` [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:191-192]().

### Staged Edits (useCurdTableData)
Edits do not trigger immediate database calls. Instead, they are staged:
1.  **Tracking**: The `updateData` state stores changes including `oldDataList`, `dataList`, and the `CRUD` type (CREATE, UPDATE, DELETE) [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:64-69]().
2.  **Visual Feedback**: Cells being edited are tracked via `editingCell` [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:124-124]().
3.  **SQL Generation**: When saving, the system generates a diff-based DDL/DML to apply changes [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:131-132]().

Sources: [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx:107-150](), [chat2db-client/src/constants/common.ts:38-44]()

---

## StatusBar & Metadata

The `StatusBar` provides contextual information about the execution result at the bottom of the `SearchResult` or `TableBox`.

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| **Data Length** | Number of rows returned in the current result set. | [chat2db-client/src/components/SearchResult/index.tsx:137-137]() |
| **Duration** | Execution time in milliseconds. | [chat2db-client/src/components/SearchResult/index.tsx:138-138]() |
| **Description** | Backend-provided summary (e.g., "Success"). | [chat2db-client/src/components/SearchResult/index.tsx:139-139]() |

---

## Error Reporting: MyNotification

The `MyNotification` system is the primary mechanism for reporting backend exceptions to the user. It provides more depth than a standard toast notification.

### Implementation Details
*   **Global Access**: The notification API is exposed via `window._notificationApi` to allow non-React utilities to trigger errors [chat2db-client/src/components/MyNotification/index.tsx:33-33]().
*   **Detailed View**: Users can click "More details" to open a modal containing the full stack trace (`errorDetail`) and request parameters [chat2db-client/src/components/MyNotification/index.tsx:45-46](), [chat2db-client/src/components/MyNotification/index.tsx:122-122]().
*   **Diagnostic Tools**: Includes a "Copy error report" feature that bundles system info, error codes, and request URLs into a JSON string for debugging [chat2db-client/src/components/MyNotification/index.tsx:86-93]().

### Data Flow for Error Reporting
Title: Error Handling Data Flow
```mermaid
graph LR
    subgraph "Backend/Service Layer"
        SRV["sqlServer API Call"] -- "Throws Error" --> REQ["createRequest Interceptor"]
    end

    subgraph "Notification System"
        REQ -- "Calls" --> WIN["window._notificationApi(IProps)"]
        WIN -- "Triggers" --> NTF["notificationApi.open"]
        NTF -- "User Action: Detail" --> MOD["Modal (Error Detail)"]
        NTF -- "User Action: Copy" --> CLIP["Clipboard (JSON Error Bundle)"]
    end
```
Sources: [chat2db-client/src/components/MyNotification/index.tsx:33-79](), [chat2db-client/src/components/MyNotification/index.tsx:86-106]()

---

## Technical Constants

### Database Type Mapping
The system uses `DatabaseTypeCode` to handle dialect-specific rendering and logic in the data grid [chat2db-client/src/constants/common.ts:1-19]().

### Data Type Resolution
The SPI layer resolves JDBC `Types` into Chat2DB's internal `DataTypeEnum` to determine how cells are rendered (e.g., as strings, numerics, or binary content) [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:61-115]().

Sources: [chat2db-client/src/constants/common.ts:1-19](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:61-115]()

---

# Page: Workspace Tabs & Layout Components

# Workspace Tabs & Layout Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/.vscode/settings.json](chat2db-client/.vscode/settings.json)
- [chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx](chat2db-client/src/blocks/Tree/functions/deleteSequence.tsx)
- [chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts](chat2db-client/src/blocks/Tree/functions/openAsyncSql.ts)
- [chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts](chat2db-client/src/blocks/Tree/hooks/useGetRightClickMenu.ts)
- [chat2db-client/src/blocks/Tree/index.tsx](chat2db-client/src/blocks/Tree/index.tsx)
- [chat2db-client/src/blocks/Tree/treeConfig.tsx](chat2db-client/src/blocks/Tree/treeConfig.tsx)
- [chat2db-client/src/components/DraggableContainer/index.tsx](chat2db-client/src/components/DraggableContainer/index.tsx)
- [chat2db-client/src/components/ExecuteSQL/index.tsx](chat2db-client/src/components/ExecuteSQL/index.tsx)
- [chat2db-client/src/components/Tabs/index.less](chat2db-client/src/components/Tabs/index.less)
- [chat2db-client/src/components/Tabs/index.tsx](chat2db-client/src/components/Tabs/index.tsx)
- [chat2db-client/src/constants/tree.ts](chat2db-client/src/constants/tree.ts)
- [chat2db-client/src/constants/workspace.ts](chat2db-client/src/constants/workspace.ts)
- [chat2db-client/src/i18n/en-us/workspace.ts](chat2db-client/src/i18n/en-us/workspace.ts)
- [chat2db-client/src/i18n/ja-jp/workspace.ts](chat2db-client/src/i18n/ja-jp/workspace.ts)
- [chat2db-client/src/i18n/tr-tr/workspace.ts](chat2db-client/src/i18n/tr-tr/workspace.ts)
- [chat2db-client/src/i18n/zh-cn/workspace.ts](chat2db-client/src/i18n/zh-cn/workspace.ts)
- [chat2db-client/src/pages/demo/index.tsx](chat2db-client/src/pages/demo/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.less](chat2db-client/src/pages/main/workspace/components/SaveList/index.less)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx](chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.less](chat2db-client/src/pages/main/workspace/components/TableList/index.less)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx](chat2db-client/src/pages/main/workspace/components/TableList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx)
- [chat2db-client/src/pages/main/workspace/store/console.ts](chat2db-client/src/pages/main/workspace/store/console.ts)
- [chat2db-client/src/service/sql.ts](chat2db-client/src/service/sql.ts)
- [chat2db-client/src/typings/common.ts](chat2db-client/src/typings/common.ts)
- [chat2db-client/src/typings/tree.ts](chat2db-client/src/typings/tree.ts)

</details>



The Workspace UI is a sophisticated layout system designed to manage multiple database interactions concurrently. It utilizes a custom tab management system, resizable split panes via draggable containers, and a persistent sidebar for saved SQL consoles.

## 1. Custom Tabs Component

The application implements a highly customized `Tabs` component located in `chat2db-client/src/components/Tabs/index.tsx`. Unlike standard UI library tabs, this component is optimized for IDE-like behavior, supporting overflow management, context menus, and persistent state rendering.

### Key Features
*   **Overflow Management**: Automatically detects if tabs exceed the container width and provides a horizontal scroll mechanism via mouse wheel listeners [chat2db-client/src/components/Tabs/index.tsx:77-91](). It also calculates whether to show a "More" dropdown [chat2db-client/src/components/Tabs/index.tsx:104-111]().
*   **Editable Names**: Supports double-click to rename a tab, which is primarily used for SQL consoles [chat2db-client/src/components/Tabs/index.tsx:156-160]().
*   **Context Menus**: Integrated `antd` Dropdown provides "Close", "Close Others", and "Close All" functionality [chat2db-client/src/components/Tabs/index.tsx:183-205]().
*   **Rendering Strategy**: Controlled by the `destroyInactiveTabPane` prop. When `false` (default), inactive tabs are hidden via CSS (`display: none`) rather than unmounted, preserving the internal state of Monaco Editors and query results [chat2db-client/src/components/Tabs/index.less:47-57]().

### Data Structure: ITabItem
| Property | Type | Description |
| :--- | :--- | :--- |
| `key` | `string \| number` | Unique identifier for the tab (e.g., console ID). |
| `label` | `ReactNode` | The display name of the tab. |
| `editableName`| `boolean` | Enables double-click renaming. |
| `children` | `ReactNode` | The content to render (ConsoleEditor, TableEditor, etc.). |

**Sources:** [chat2db-client/src/components/Tabs/index.tsx:10-27](), [chat2db-client/src/components/Tabs/index.less:27-57]()

---

## 2. Workspace Layout Structure

The workspace layout is managed by `WorkspaceRight`, which coordinates the central editor area and the right-side extension panels.

### Layout Logic Diagram
This diagram bridges the visual layout names to the React components and state variables.

```mermaid
graph TD
    subgraph "WorkspaceRight [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx]"
        A["DraggableContainer"] --> B["WorkspaceTabs"]
        A --> C["WorkspaceExtendBody"]
        D["WorkspaceExtendNav"]
    end

    subgraph "Layout State [useWorkspaceStore]"
        E["panelRightWidth"] -.->|"Sets CSS width"| C
        F["currentWorkspaceExtend"] -.->|"Controls visibility"| C
        G["panelRight"] -.->|"Boolean toggle"| D
    end

    B -->|"Main Content Area"| H["SQL Editor / Data Grid"]
    C -->|"Extension Panel"| I["SaveList / History / AI"]
```
**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx:13-51](), [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less:3-23]()

### DraggableContainer
The `DraggableContainer` component provides the resizable split between the main editor and the extension sidebar. It tracks mouse movements to update the `panelRightWidth` in the global workspace store [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx:24-35]().

---

## 3. WorkspaceTabs Management

`WorkspaceTabs` is the specific implementation of the generic `Tabs` component for the SQL workspace. It manages a list of open "Consoles" or "Table Editors".

### Tab Lifecycle & Persistence
1.  **Opening**: When a user clicks a table or "New Query" in the `TableList` tree, a new tab item is pushed into the workspace store.
2.  **Rendering**: The `WorkspaceTabs` component maps these store items to `ITabItem` objects.
3.  **SQL Console Connection**: When a console tab is activated, the system may trigger `sqlService.connectConsole` to ensure the backend session is active for that specific console ID [chat2db-client/src/service/sql.ts:54-54]().

**Sources:** [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx:1-20](), [chat2db-client/src/service/sql.ts:42-54]()

---

## 4. Sidebar Components: SaveList & TableList

The workspace features two primary navigation sidebars: the Database Object Tree (`TableList`) and the persisted console list (`SaveList`).

### SaveList (Persisted SQL Consoles)
The `SaveList` component, rendered within the `WorkspaceExtendBody`, displays SQL consoles that have been saved to the database. This allows users to persist complex queries across sessions.
*   **Data Fetching**: It interacts with the `OperationSavedController` on the backend.
*   **Integration**: Clicking an item in the `SaveList` dispatches an action to open a new tab in `WorkspaceTabs`.

### TableList & Tree Component
The `TableList` acts as the entry point for the workspace. It uses a recursive `Tree` component to display the database hierarchy.

```mermaid
sequenceDiagram
    participant TL as TableList
    participant TC as treeConfig
    participant API as Backend API
    participant T as Tree Component

    TL->>TC: getChildren(dataSourceId)
    TC->>API: GET /api/rdb/ddl/database_schema_list
    API-->>TC: MetaSchemaVO (Databases/Schemas)
    TC-->>TL: ITreeNode[]
    TL->>T: Render with treeData
    Note over T: Virtual Scrolling enabled<br/>(itemHeight: 26px)
```
**Sources:** [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx:25-51](), [chat2db-client/src/blocks/Tree/index.tsx:107-126](), [chat2db-client/src/service/sql.ts:136-139]()

### Virtualized Tree Implementation
To handle databases with thousands of tables, the `Tree` component implements a manual virtual scrolling logic:
*   **`smoothTree`**: Flattens the hierarchical `ITreeNode` structure into a linear array for indexing [chat2db-client/src/blocks/Tree/index.tsx:40-52]().
*   **`startIdx`**: Calculated based on `scrollTop` and `itemHeight` (26px) to determine which slice of nodes to render [chat2db-client/src/blocks/Tree/index.tsx:119-123]().
*   **Search**: Uses a Depth-First Search (`dfs`) to filter nodes while maintaining the parent path visibility [chat2db-client/src/blocks/Tree/index.tsx:76-105]().

**Sources:** [chat2db-client/src/blocks/Tree/index.tsx:40-105](), [chat2db-client/src/blocks/Tree/index.tsx:119-126]()

---

# Page: Table & Sequence Editors

# Table & Sequence Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/DatabaseTableEditor/BaseInfo/index.less](chat2db-client/src/blocks/DatabaseTableEditor/BaseInfo/index.less)
- [chat2db-client/src/blocks/DatabaseTableEditor/BaseInfo/index.tsx](chat2db-client/src/blocks/DatabaseTableEditor/BaseInfo/index.tsx)
- [chat2db-client/src/blocks/DatabaseTableEditor/ColumnList/index.less](chat2db-client/src/blocks/DatabaseTableEditor/ColumnList/index.less)
- [chat2db-client/src/blocks/DatabaseTableEditor/ColumnList/index.tsx](chat2db-client/src/blocks/DatabaseTableEditor/ColumnList/index.tsx)
- [chat2db-client/src/blocks/DatabaseTableEditor/IncludeCol/index.less](chat2db-client/src/blocks/DatabaseTableEditor/IncludeCol/index.less)
- [chat2db-client/src/blocks/DatabaseTableEditor/IncludeCol/index.tsx](chat2db-client/src/blocks/DatabaseTableEditor/IncludeCol/index.tsx)
- [chat2db-client/src/blocks/DatabaseTableEditor/IndexList/index.less](chat2db-client/src/blocks/DatabaseTableEditor/IndexList/index.less)
- [chat2db-client/src/blocks/DatabaseTableEditor/IndexList/index.tsx](chat2db-client/src/blocks/DatabaseTableEditor/IndexList/index.tsx)
- [chat2db-client/src/blocks/DatabaseTableEditor/index.less](chat2db-client/src/blocks/DatabaseTableEditor/index.less)
- [chat2db-client/src/blocks/DatabaseTableEditor/index.tsx](chat2db-client/src/blocks/DatabaseTableEditor/index.tsx)
- [chat2db-client/src/blocks/SequenceEditor/BaseInfo/index.less](chat2db-client/src/blocks/SequenceEditor/BaseInfo/index.less)
- [chat2db-client/src/blocks/SequenceEditor/BaseInfo/index.tsx](chat2db-client/src/blocks/SequenceEditor/BaseInfo/index.tsx)
- [chat2db-client/src/blocks/SequenceEditor/IncludeCol/index.less](chat2db-client/src/blocks/SequenceEditor/IncludeCol/index.less)
- [chat2db-client/src/blocks/SequenceEditor/IncludeCol/index.tsx](chat2db-client/src/blocks/SequenceEditor/IncludeCol/index.tsx)
- [chat2db-client/src/blocks/SequenceEditor/RealTimeSQL/index.less](chat2db-client/src/blocks/SequenceEditor/RealTimeSQL/index.less)
- [chat2db-client/src/blocks/SequenceEditor/RealTimeSQL/index.tsx](chat2db-client/src/blocks/SequenceEditor/RealTimeSQL/index.tsx)
- [chat2db-client/src/blocks/SequenceEditor/index.less](chat2db-client/src/blocks/SequenceEditor/index.less)
- [chat2db-client/src/blocks/SequenceEditor/index.tsx](chat2db-client/src/blocks/SequenceEditor/index.tsx)
- [chat2db-client/src/components/CustomSelect/index.tsx](chat2db-client/src/components/CustomSelect/index.tsx)
- [chat2db-client/src/components/ViewDDL/index.less](chat2db-client/src/components/ViewDDL/index.less)
- [chat2db-client/src/components/ViewDDL/index.tsx](chat2db-client/src/components/ViewDDL/index.tsx)
- [chat2db-client/src/constants/editTable.ts](chat2db-client/src/constants/editTable.ts)
- [chat2db-client/src/i18n/en-us/editTable.ts](chat2db-client/src/i18n/en-us/editTable.ts)
- [chat2db-client/src/i18n/zh-cn/editTable.ts](chat2db-client/src/i18n/zh-cn/editTable.ts)
- [chat2db-client/src/pages/main/workspace/components/ViewAllTable/index.less](chat2db-client/src/pages/main/workspace/components/ViewAllTable/index.less)
- [chat2db-client/src/pages/main/workspace/components/ViewAllTable/index.tsx](chat2db-client/src/pages/main/workspace/components/ViewAllTable/index.tsx)
- [chat2db-client/src/typings/database.ts](chat2db-client/src/typings/database.ts)
- [chat2db-client/src/typings/editTable.ts](chat2db-client/src/typings/editTable.ts)

</details>



The **Table & Sequence Editors** provide a visual interface for Data Definition Language (DDL) operations. Instead of writing complex `ALTER TABLE` or `CREATE TABLE` statements manually, users manipulate structured data in the UI, which the system then translates into database-specific SQL by calculating the diff between the original and modified states.

## DatabaseTableEditor Architecture

The `DatabaseTableEditor` is a composite block that manages the lifecycle of table metadata editing. It uses a `React.Context` named `Context` to share table details, database-specific field capabilities, and component references across its sub-panels [chat2db-client/src/blocks/DatabaseTableEditor/index.tsx:33-41]().

### Visual DDL Editing Workflow

1.  **Initialization**: The component fetches table details via `sqlService.getTableDetails` and database-specific metadata (types, charsets, index types) via `sqlService.getDatabaseFieldTypeList` [chat2db-client/src/blocks/DatabaseTableEditor/index.tsx:123-179]().
2.  **State Management**: It maintains two versions of the table state: `oldTableDetails` (the current state in the DB) and `tableDetails` (the local modifications) [chat2db-client/src/blocks/DatabaseTableEditor/index.tsx:72-73]().
3.  **Diff Generation**: When the user clicks "Save", the `submit` function gathers data from all sub-panel refs (`baseInfoRef`, `columnListRef`, `indexListRef`) and calls `sqlService.getModifyTableSql` [chat2db-client/src/blocks/DatabaseTableEditor/index.tsx:206-232]().
4.  **Execution**: The generated SQL is presented in an `ExecuteSQL` modal for final review and execution [chat2db-client/src/blocks/DatabaseTableEditor/index.tsx:227-230]().

### Editor Data Flow

The following diagram illustrates how natural language concepts of "Columns" and "Indexes" map to the internal editor state and the final DDL generation.

**Table Editor Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TableDef["Table Definition"]
        ColDef["Column (Name, Type, Nullable)"]
        IdxDef["Index (Name, Type, Columns)"]
    end

    subgraph "Code Entity Space (Frontend)"
        Editor["DatabaseTableEditor [blocks/DatabaseTableEditor/index.tsx]"]
        ITableInfo["IEditTableInfo [typings/editTable.ts]"]
        ICol["IColumnItemNew [typings/editTable.ts]"]
        IIdx["IIndexItem [typings/editTable.ts]"]
        
        Editor -->|uses| ITableInfo
        ITableInfo -->|contains| ICol
        ITableInfo -->|contains| IIdx
    end

    subgraph "DDL Generation"
        GetSQL["getModifyTableSql [service/sql.ts]"]
        Diff["SQL Builder (Backend SPI)"]
    end

    TableDef -.-> Editor
    ColDef -.-> ICol
    IdxDef -.-> IIdx
    Editor -->|params: oldTable, newTable| GetSQL
    GetSQL --> Diff
```
Sources: [chat2db-client/src/blocks/DatabaseTableEditor/index.tsx:206-232](), [chat2db-client/src/typings/editTable.ts:12-81]()

---

## Sub-Panel Implementation

The editor is divided into three primary tabs, each managed by a specialized component.

### 1. BaseInfo (Table Metadata)
Handles high-level table properties like name, comment, engine, and character set. It is database-aware; for example, it only displays Engine and Auto-increment values if the `databaseType` is `MYSQL` [chat2db-client/src/blocks/DatabaseTableEditor/BaseInfo/index.tsx:57-69]().

### 2. ColumnList (Field Editor)
A complex grid allowing users to add, delete, and reorder columns using `@dnd-kit`.
-   **Operation Tracking**: Each column tracks its state via `EditColumnOperationType` (`ADD`, `MODIFY`, `DELETE`) [chat2db-client/src/constants/editTable.ts:1-8]().
-   **Dynamic Editing**: When a user selects a column type, the `editingConfig` updates to enable/disable fields like `columnSize` or `decimalDigits` based on what that specific database type supports [chat2db-client/src/blocks/DatabaseTableEditor/ColumnList/index.tsx:112-119]().
-   **Sources**: [chat2db-client/src/blocks/DatabaseTableEditor/ColumnList/index.tsx:97-121]().

### 3. IndexList & IncludeCol
The `IndexList` manages table indexes. Each index can contain multiple columns, which are managed by the `IncludeCol` sub-component [chat2db-client/src/blocks/DatabaseTableEditor/IndexList/index.tsx:20-21]().
-   **IncludeCol**: Provides a selection interface to pick columns from the current `ColumnList` to include in the index [chat2db-client/src/blocks/DatabaseTableEditor/IncludeCol/index.tsx:77-80]().
-   **Sources**: [chat2db-client/src/blocks/DatabaseTableEditor/IndexList/index.tsx:174-178](), [chat2db-client/src/blocks/DatabaseTableEditor/IncludeCol/index.tsx:226-232]().

---

## Sequence Editor

The `SequenceEditor` provides a similar visual interface for database sequences (primarily used in PostgreSQL, Oracle, and SQL Server).

**Sequence Editor Flow**
```mermaid
sequenceDiagram
    participant User
    participant SE["SequenceEditor [blocks/SequenceEditor/index.tsx]"]
    participant Srv["sqlService [service/sql.ts]"]
    participant SPI["Backend SqlBuilder"]

    User->>SE: Open Sequence Tab
    SE->>Srv: getSequenceDetails()
    Srv-->>SE: ISequenceInfo
    User->>SE: Modify Min/Max/Start Values
    User->>SE: Click Save
    SE->>Srv: getModifySequenceSql(oldSequence, newSequence)
    Srv->>SPI: Generate Dialect SQL
    SPI-->>SE: SQL Preview
    SE->>User: Show ExecuteSQL Modal
```
Sources: [chat2db-client/src/blocks/SequenceEditor/index.tsx:79-102](), [chat2db-client/src/blocks/SequenceEditor/index.tsx:104-133]()

### Key Logic:
-   **Validation**: Before generating SQL, the editor performs basic validation, such as ensuring the minimum value does not exceed the start value [chat2db-client/src/blocks/SequenceEditor/index.tsx:106-109]().
-   **Diff Logic**: Like the table editor, it sends both the `oldSequence` and `newSequence` to the backend to generate a precise `ALTER SEQUENCE` statement [chat2db-client/src/blocks/SequenceEditor/index.tsx:116-131]().

---

## Technical Reference: Typings and Constants

### EditColumnOperationType
Used to flag how a specific row in the Column or Index list has changed relative to the database state.
| Type | Value | Description |
| :--- | :--- | :--- |
| `Add` | `ADD` | New entity to be created via `ADD COLUMN` or `CREATE INDEX`. |
| `Modify` | `MODIFY` | Existing entity changed; generates `MODIFY COLUMN` or `RENAME`. |
| `Delete` | `DELETE` | Entity marked for removal; generates `DROP`. |
Sources: [chat2db-client/src/constants/editTable.ts:1-8]()

### Database Support Metadata
The frontend relies on `IDatabaseSupportField` to determine what UI controls to show for a specific database connection.
-   `supportAutoIncrement`: Toggles the auto-increment checkbox.
-   `supportLength`: Toggles the "Size" input field.
-   `supportScale`: Toggles the "Decimal Point" input field.
Sources: [chat2db-client/src/typings/database.ts:74-87]()

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts](chat2db-client/src/components/ConnectionEdit/config/dataSource.ts)
- [chat2db-client/src/components/ConnectionEdit/index.tsx](chat2db-client/src/components/ConnectionEdit/index.tsx)
- [chat2db-client/src/components/Loading/Loading/index.tsx](chat2db-client/src/components/Loading/Loading/index.tsx)
- [chat2db-client/src/components/Loading/LoadingLiquid/index.tsx](chat2db-client/src/components/Loading/LoadingLiquid/index.tsx)
- [chat2db-client/src/components/UploadDriver/index.tsx](chat2db-client/src/components/UploadDriver/index.tsx)
- [chat2db-client/src/constants/database.ts](chat2db-client/src/constants/database.ts)
- [chat2db-client/src/i18n/en-us/connection.ts](chat2db-client/src/i18n/en-us/connection.ts)
- [chat2db-client/src/i18n/zh-cn/connection.ts](chat2db-client/src/i18n/zh-cn/connection.ts)
- [chat2db-client/src/pages/main/connection/index.less](chat2db-client/src/pages/main/connection/index.less)
- [chat2db-client/src/pages/main/connection/index.tsx](chat2db-client/src/pages/main/connection/index.tsx)
- [chat2db-client/src/pages/main/workspace/index.less](chat2db-client/src/pages/main/workspace/index.less)
- [chat2db-client/src/pages/main/workspace/index.tsx](chat2db-client/src/pages/main/workspace/index.tsx)
- [chat2db-client/src/service/connection.ts](chat2db-client/src/service/connection.ts)
- [chat2db-client/src/typings/connection.ts](chat2db-client/src/typings/connection.ts)
- [chat2db-client/src/utils/database.ts](chat2db-client/src/utils/database.ts)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/pom.xml](chat2db-server/chat2db-plugins/chat2db-timeplus/pom.xml)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusDBManage.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusMetaData.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusPlugin.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusPlugin.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/builder/TimeplusSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/builder/TimeplusSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/timeplus.json](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/timeplus.json)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/type/TimeplusColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/type/TimeplusColumnTypeEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/JdbcDriverServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/JdbcDriverServiceImpl.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ConnectionException.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ConnectionException.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceTestRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceTestRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/vo/DataSourceVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/vo/DataSourceVO.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java)

</details>



Connection Management in Chat2DB encompasses the entire lifecycle of a database connection, from frontend configuration and JDBC driver orchestration to backend persistence and secure tunnel establishment. The system is designed to be extensible, supporting a wide array of database types via a plugin-based architecture.

### Overview of Connection Flow

The process begins in the frontend `ConnectionsPage`, where users can create, edit, or clone data source configurations. These configurations are sent to the backend `DataSourceController`, which interacts with the `DataSourceService` to validate credentials, test connectivity, and store the metadata in the local H2 database.

#### Natural Language to Code Entity Mapping: Connection Lifecycle

The following diagram illustrates how user actions in the UI translate into specific code entities and service calls.

```mermaid
graph TD
    subgraph "UI (Natural Language Space)"
        A["'Add Connection' Button"]
        B["'Test' Button"]
        C["'Connect' (Double Click)"]
    end

    subgraph "Code Entity Space (chat2db-client)"
        A1["ConnectionsPage [chat2db-client/src/pages/main/connection/index.tsx:31-197]"]
        A2["ConnectionEdit [chat2db-client/src/components/ConnectionEdit/index.tsx:40-233]"]
        A3["connectionService.save [chat2db-client/src/service/connection.ts:35-38]"]
        A4["connectionService.test [chat2db-client/src/service/connection.ts:42-45]"]
    end

    subgraph "Code Entity Space (chat2db-server)"
        S1["DataSourceController [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java]"]
        S2["IDriverManager [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:32]"]
    end

    A --> A1
    A1 --> A2
    B --> A2
    A2 --> A3
    A2 --> A4
    A3 --> S1
    A4 --> S1
    C --> A1
    S1 --> S2
```

**Sources:** [chat2db-client/src/pages/main/connection/index.tsx:31-197](), [chat2db-client/src/components/ConnectionEdit/index.tsx:40-233](), [chat2db-client/src/service/connection.ts:35-45](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:32]()

---

## Connection UI & Driver Upload

The frontend management interface is centered around the `ConnectionsPage` [chat2db-client/src/pages/main/connection/index.tsx:31](), which provides a split-view layout: a left-hand sidebar listing existing connections and a right-hand detail area powered by the `CreateConnection` block.

Key UI Features:
*   **Dynamic Form Generation**: The `ConnectionEdit` component uses `dataSourceFormConfigs` [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts:145]() to render database-specific input fields (Host, Port, SID vs Service Name, etc.).
*   **Driver Management**: Users can manage JDBC drivers via the `Driver` component [chat2db-client/src/components/ConnectionEdit/index.tsx:102](), which supports downloading default drivers or uploading custom JAR files via `UploadDriver`.
*   **Environment Tagging**: Connections are associated with environments (e.g., Daily, Product) which are visually distinguished by colors in the sidebar [chat2db-client/src/pages/main/connection/index.tsx:141]().

For details, see [Connection UI & Driver Upload](#4.1).

**Sources:** [chat2db-client/src/pages/main/connection/index.tsx:31-197](), [chat2db-client/src/components/ConnectionEdit/index.tsx:1-233](), [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts:145-261]()

---

## Server-Side Connection & Driver Management

The backend provides the logic for securely establishing and pooling connections. When a connection is requested, the `IDriverManager` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:32]() handles the isolation of JDBC drivers using custom class loaders [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:156]().

Key Backend Components:
*   **Secure Tunneling**: Supports SSH tunneling via `JSch`, allowing Chat2DB to connect to databases behind firewalls. This is managed by `testSSH` [chat2db-client/src/service/connection.ts:47-50]() and backend SSH managers.
*   **Driver Isolation**: To prevent dependency conflicts between different database versions (e.g., MySQL 5 vs 8), `IDriverManager` maintains a `CLASS_LOADER_MAP` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:34]() to isolate driver instances.
*   **Connection Testing**: The `test` endpoint [chat2db-client/src/service/connection.ts:42]() allows for non-destructive connectivity checks before saving a configuration.

#### Data Flow: JDBC Connection Establishment

This diagram bridges the configuration data provided by the user to the low-level JDBC `Connection` object.

```mermaid
graph LR
    subgraph "Config Space"
        C1["DataSourceCreateRequest"]
        C2["DriverConfig [ai.chat2db.spi.config.DriverConfig]"]
    end

    subgraph "Execution Space"
        E1["IDriverManager.getConnection()"]
        E2["URLClassLoader [java.net.URLClassLoader]"]
        E3["JDBC Driver [java.sql.Driver]"]
        E4["java.sql.Connection"]
    end

    C1 --> C2
    C2 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
```

For details, see [Server-Side Connection & Driver Management](#4.2).

**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:32-181](), [chat2db-client/src/service/connection.ts:42-50]()

---

## Summary Table: Connection Operations

| Operation | Frontend Service | Backend Controller Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Save** | `connectionService.save` | `/api/connection/datasource/create` | Persists new connection metadata. |
| **Test** | `connectionService.test` | `/api/connection/datasource/pre_connect` | Validates JDBC connectivity. |
| **Clone** | `connectionService.clone` | `/api/connection/datasource/clone` | Duplicates an existing config. |
| **SSH Test** | `connectionService.testSSH` | `/api/connection/ssh/pre_connect` | Validates SSH tunnel credentials. |
| **Driver List** | `connectionService.getDriverList` | `/api/jdbc/driver/list` | Fetches available JDBC drivers for a DB type. |

**Sources:** [chat2db-client/src/service/connection.ts:25-106]()

---

# Page: Connection UI & Driver Upload

# Connection UI & Driver Upload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [chat2db-client/src/blocks/CreateConnection/index.less](chat2db-client/src/blocks/CreateConnection/index.less)
- [chat2db-client/src/blocks/CreateConnection/index.tsx](chat2db-client/src/blocks/CreateConnection/index.tsx)
- [chat2db-client/src/blocks/Tree/functions/refresh.ts](chat2db-client/src/blocks/Tree/functions/refresh.ts)
- [chat2db-client/src/blocks/Tree/hooks/useTreeNodeFocus.ts](chat2db-client/src/blocks/Tree/hooks/useTreeNodeFocus.ts)
- [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts](chat2db-client/src/components/ConnectionEdit/config/dataSource.ts)
- [chat2db-client/src/components/ConnectionEdit/index.tsx](chat2db-client/src/components/ConnectionEdit/index.tsx)
- [chat2db-client/src/components/ImportBlock/index.tsx](chat2db-client/src/components/ImportBlock/index.tsx)
- [chat2db-client/src/components/ImportConnection/index.tsx](chat2db-client/src/components/ImportConnection/index.tsx)
- [chat2db-client/src/components/Loading/Loading/index.tsx](chat2db-client/src/components/Loading/Loading/index.tsx)
- [chat2db-client/src/components/Loading/LoadingLiquid/index.tsx](chat2db-client/src/components/Loading/LoadingLiquid/index.tsx)
- [chat2db-client/src/components/UploadDriver/index.tsx](chat2db-client/src/components/UploadDriver/index.tsx)
- [chat2db-client/src/constants/database.ts](chat2db-client/src/constants/database.ts)
- [chat2db-client/src/i18n/en-us/connection.ts](chat2db-client/src/i18n/en-us/connection.ts)
- [chat2db-client/src/i18n/zh-cn/connection.ts](chat2db-client/src/i18n/zh-cn/connection.ts)
- [chat2db-client/src/pages/main/connection/index.less](chat2db-client/src/pages/main/connection/index.less)
- [chat2db-client/src/pages/main/connection/index.tsx](chat2db-client/src/pages/main/connection/index.tsx)
- [chat2db-client/src/pages/main/workspace/index.less](chat2db-client/src/pages/main/workspace/index.less)
- [chat2db-client/src/pages/main/workspace/index.tsx](chat2db-client/src/pages/main/workspace/index.tsx)
- [chat2db-client/src/service/connection.ts](chat2db-client/src/service/connection.ts)
- [chat2db-client/src/typings/connection.ts](chat2db-client/src/typings/connection.ts)
- [chat2db-client/src/utils/database.ts](chat2db-client/src/utils/database.ts)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/pom.xml](chat2db-server/chat2db-plugins/chat2db-timeplus/pom.xml)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusDBManage.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusMetaData.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusPlugin.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/TimeplusPlugin.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/builder/TimeplusSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/builder/TimeplusSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/timeplus.json](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/timeplus.json)
- [chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/type/TimeplusColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-timeplus/src/main/java/ai/chat2db/plugin/timeplus/type/TimeplusColumnTypeEnum.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/CommonCipher.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/CommonCipher.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat11Cipher.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat11Cipher.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat12Cipher.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat12Cipher.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DBSValueEncryptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DBSValueEncryptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DefaultValueEncryptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DefaultValueEncryptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/DataBaseType.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/DataBaseType.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/ExportConstants.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/ExportConstants.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/VersionEnum.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/VersionEnum.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/factory/CipherFactory.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/factory/CipherFactory.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/ConverterService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/ConverterService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/vo/UploadVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/vo/UploadVO.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/FileUtils.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/FileUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/XMLUtils.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/XMLUtils.java)

</details>



This page details the frontend implementation of the connection management interface and the supporting mechanisms for custom JDBC driver management and third-party connection imports.

## Connection Management Layout

The connection management interface is primarily defined in the `ConnectionsPage` component. It utilizes a split-pane layout consisting of a sidebar for the connection list and a main content area for the connection editor.

### ConnectionsPage Structure
The page is located at `chat2db-client/src/pages/main/connection/index.tsx`. It manages the selection state of connections and coordinates between the list and the editor.

*   **Left Layout (`layoutLeft`)**: Displays the connection list. Each item is rendered within a `Dropdown` to provide a context menu for actions like "Connect", "Copy", and "Remove" [chat2db-client/src/pages/main/connection/index.tsx:122-154]().
*   **Right Layout (`layoutRight`)**: Houses the `CreateConnection` block, which wraps the `ConnectionEdit` component [chat2db-client/src/pages/main/connection/index.tsx:186-191]().

### Data Flow & Interactions
When a user clicks a connection in the sidebar, the `handleMenuItemSingleClick` function updates the `connectionActiveId` [chat2db-client/src/pages/main/connection/index.tsx:42-46](). This triggers a `useEffect` hook that fetches the connection details via `connectionService.getDetails` [chat2db-client/src/pages/main/connection/index.tsx:58-71](). Double-clicking an item sets the active connection in the global workspace store and navigates the user to the workspace tab [chat2db-client/src/pages/main/connection/index.tsx:49-52]().

**Entity Association: UI to Service Layer**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Connection Sidebar"]
        Editor["Connection Form"]
        TestBtn["Test Connection Button"]
    end

    subgraph "Code Entity Space"
        CP["ConnectionsPage (index.tsx)"]
        CE["ConnectionEdit (index.tsx)"]
        CS["connectionService (connection.ts)"]
        DS["dataSourceFormConfigs (dataSource.ts)"]
    end

    UI -->|onClick| CP
    CP -->|getDetails| CS
    CP -->|render| CE
    CE -->|uses| DS
    CE -->|save/test| CS
```
*Sources: [chat2db-client/src/pages/main/connection/index.tsx:31-198](), [chat2db-client/src/components/ConnectionEdit/index.tsx:40-136](), [chat2db-client/src/service/connection.ts:28-106]()*

---

## ConnectionEdit & DataSource Configuration

The `ConnectionEdit` component is a dynamic form builder that adapts based on the selected database type [chat2db-client/src/components/ConnectionEdit/index.tsx:40-41]().

### Dynamic Form Configuration
The form structure is driven by `dataSourceFormConfigs` found in `chat2db-client/src/components/ConnectionEdit/config/dataSource.ts`. Each database type (e.g., MySQL, PostgreSQL) has a specific configuration object defining:
*   **baseInfo**: Standard fields like Host, Port, User, and Password [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts:148-241]().
*   **ssh**: SSH tunnel configuration [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts:6-130]().
*   **extendInfo**: Default JDBC properties (e.g., `tinyInt1isBit=false` for MySQL) [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts:246-259]().

### Key Functions
*   **`getData()`**: Aggregates data from the `baseInfoForm`, `sshForm`, and the advanced properties table into a single `IConnectionDetails` object [chat2db-client/src/components/ConnectionEdit/index.tsx:142-169]().
*   **`saveConnection(type)`**: Handles the logic for `TEST`, `SAVE`, or `UPDATE` operations. It invokes the corresponding methods in `connectionService` [chat2db-client/src/components/ConnectionEdit/index.tsx:172-233]().

*Sources: [chat2db-client/src/components/ConnectionEdit/index.tsx:1-233](), [chat2db-client/src/components/ConnectionEdit/config/dataSource.ts:145-261]()*

---

## Driver Management & Upload

Chat2DB allows users to manage JDBC drivers for different database types. This is handled via the `Driver` sub-component and the `UploadDriver` utility.

### Driver UI Logic
The `Driver` component within `ConnectionEdit` allows users to select from available drivers or upload custom ones [chat2db-client/src/components/ConnectionEdit/index.tsx:100-103](). It communicates with the backend via:
*   `getDriverList`: Fetches available JDBC drivers for a specific `dbType` [chat2db-client/src/service/connection.ts:67-70]().
*   `downloadDriver`: Triggers a backend process to download missing drivers [chat2db-client/src/service/connection.ts:71-73]().
*   `saveDriver`: Uploads custom JAR files and registers the `jdbcDriverClass` [chat2db-client/src/service/connection.ts:75]().

**Entity Association: Driver Upload Data Flow**

```mermaid
sequenceDiagram
    participant U as User
    participant UD as UploadDriver Component
    participant CS as connectionService
    participant BC as DriverController (Backend)

    U->>UD: Selects JAR file
    UD->>CS: saveDriver(multipartFiles, dbType)
    CS->>BC: POST /api/jdbc/driver/save
    BC-->>CS: Success/Failure
    CS-->>UD: Notify UI
```
*Sources: [chat2db-client/src/components/ConnectionEdit/index.tsx:100-103](), [chat2db-client/src/service/connection.ts:67-77]()*

---

## Import Connection (Navicat & DBeaver)

The `ConverterServiceImpl` in the backend handles the complex task of importing connection metadata from other database tools.

### Implementation Detail
The service supports two primary formats:
1.  **Navicat (.ncx)**: Parses XML files. It identifies the version (Navicat 11 vs 12+) to select the correct decryption algorithm for passwords via `CipherFactory` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:116-121]().
2.  **DBeaver (.dbp)**: Unzips the export file and parses the `meta` XML to extract connection strings and credentials [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:159-168]().

### Connection String Parsing
The backend uses regex patterns to extract host and port information from JDBC URLs during import:
*   `IP_PORT`: `jdbc:(?<type>[a-z]+)://(?<host>[a-zA-Z0-9-//.]+):(?<port>[0-9]+)` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:91]().
*   `ORACLE_IP_PORT`: Specifically for Oracle's unique JDBC syntax [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:95]().

*Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:98-168](), [chat2db-client/src/components/ImportConnection/index.tsx]() (referenced in page purpose).*

---

## Environment & Database Selection

### ConnectionEnv Selector
Connections are associated with environments (e.g., Daily, Product). The `ConnectionEdit` component fetches these via `connectionService.getEnvList` and populates the `environmentId` field in the form [chat2db-client/src/components/ConnectionEdit/index.tsx:60-86]().

### Database/Schema Cascader
In the workspace and connection management, the application provides selectors for specific databases and schemas:
*   `getDatabaseList`: Retrieves all databases for a given data source [chat2db-client/src/service/connection.ts:58-60]().
*   `getSchemaList`: Retrieves schemas for a specific database [chat2db-client/src/service/connection.ts:62-65]().

*Sources: [chat2db-client/src/service/connection.ts:58-77](), [chat2db-client/src/components/ConnectionEdit/index.tsx:60-86]()*

---

# Page: Server-Side Connection & Driver Management

# Server-Side Connection & Driver Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG_CN.md](CHANGELOG_CN.md)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.less](chat2db-client/src/components/SearchResult/components/TableBox/index.less)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx](chat2db-client/src/components/SearchResult/components/TableBox/index.tsx)
- [chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts](chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/ChartService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/ChartService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceAccessBusinessService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceAccessBusinessService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceAccessBusinessServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceAccessBusinessServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/JdbcDriverServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/JdbcDriverServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/PermissionUtils.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/PermissionUtils.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java)
- [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java](chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ConnectionException.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ConnectionException.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/aspect/ConnectionInfoHandler.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/aspect/ConnectionInfoHandler.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceTestRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceTestRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/vo/DataSourceVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/vo/DataSourceVO.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java)
- [chat2db-server/chat2db-spi/pom.xml](chat2db-server/chat2db-spi/pom.xml)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/config/DriverConfig.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/config/DriverConfig.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/KeyValue.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/KeyValue.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/SSLInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/SSLInfo.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java)

</details>



This page details the backend infrastructure responsible for managing database connections, custom JDBC drivers, and secure credential handling. The system utilizes a specialized class-loading mechanism for drivers, a managed connection pool, and SSH tunneling support.

## Connection Lifecycle & API

The entry point for connection management is the `DataSourceController`, which exposes REST endpoints for testing, creating, and connecting to data sources.

### Key Controller Endpoints
- **Pre-connect Test**: `/api/connection/datasource/pre_connect` validates connection parameters before saving [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java:88-92]().
- **Establish Connection**: `/api/connection/datasource/connect` triggers the initial database handshake and returns the list of available databases/schemas [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java:122-127]().
- **SSH Test**: `/api/connection/ssh/pre_connect` validates SSH tunnel credentials independently [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java:100-114]().

### Connection Data Flow
The following diagram illustrates the flow from a REST request to the low-level JDBC driver.

**Connection Establishment Flow**
```mermaid
sequenceDiagram
    participant C as DataSourceController
    participant S as DataSourceServiceImpl
    participant J as JdbcUtils
    participant D as IDriverManager
    participant SSH as SSHManager

    C->>S: preConnect(param)
    S->>J: testConnect(...)
    alt SSH Enabled
        J->>SSH: getSSHSession(sshInfo)
        SSH-->>J: session (Local Port Forwarding)
    end
    J->>D: getConnection(url, user, pass, driverConfig)
    D->>D: getClassLoader(driverConfig)
    D-->>J: java.sql.Connection
    J-->>S: DataSourceConnect (Success/Fail)
    S-->>C: ActionResult
```
Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/DataSourceController.java:88-92](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:145-163](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:38-55]()

---

## Driver Management & IDriverManager

Chat2DB supports dynamic JDBC driver loading to allow users to upload their own drivers without restarting the server.

### Isolation via ClassLoaders
To prevent version conflicts between different database drivers (e.g., two different versions of a MySQL driver), `IDriverManager` maintains a `CLASS_LOADER_MAP` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:34](). Each driver configuration uses its own `URLClassLoader` based on the JAR file paths provided in the `DriverConfig` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:156-173]().

### Driver Entry Caching
Drivers are instantiated and cached in `DRIVER_ENTRY_MAP` to avoid the overhead of repeated reflection [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:35]().

Sources: [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:137-154](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/IDriverManager.java:156-173]()

---

## Connection Pooling

The `ConnectionPool` class manages the lifecycle of active database connections to optimize performance.

- **Storage**: Active connections are stored in a `ConcurrentHashMap<String, ConnectInfo>` named `CONNECTION_MAP` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java:15]().
- **Eviction Policy**: A background thread runs every 10 minutes to close connections that have been idle for more than 20 minutes and have a reference count of zero [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java:18-41]().
- **Reference Counting**: The pool uses `incrementRefCount()` and `decrementRefCount()` to track how many active tasks are using a specific connection, ensuring a connection is not closed while in use [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java:79-150]().

Sources: [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java:13-59](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java:62-120]()

---

## SSH Tunneling via SSHManager

When a data source is configured to use SSH, Chat2DB establishes a tunnel before attempting the JDBC connection.

1. **Session Creation**: `SSHManager.getSSHSession` uses the JSch library to create an SSH session [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:158]().
2. **Port Forwarding**: The system sets up local port forwarding. The JDBC URL is then dynamically modified to point to `127.0.0.1` and the local forwarded port instead of the remote host/port [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:159]().
3. **Cleanup**: Sessions and port forwardings are closed in the `finally` block of `testConnect` or when the connection is released [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:183-192]().

Sources: [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:155-160](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:183-193]()

---

## Context Management & Security

### ConnectionInfoHandler (AOP)
Chat2DB uses a Spring AOP aspect, `ConnectionInfoHandler`, triggered by the `@ConnectionInfoAspect` annotation [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/aspect/ConnectionInfoHandler.java:38-39]().

- **Role**: It intercepts web requests containing `DataSourceBaseRequest` or similar objects.
- **Behavior**: It extracts the `dataSourceId`, retrieves the connection details from the database, and populates the `Chat2DBContext` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/aspect/ConnectionInfoHandler.java:45-59](). This ensures that downstream services (like the SQL executor) have access to the current connection's `ConnectInfo` without passing it as an explicit parameter.

### Credential Encryption
Stored database credentials (passwords) are protected using DES encryption. The `DesUtil` class is utilized during the persistence layer's conversion process (e.g., in `DataSourceConverter`) to encrypt passwords before saving to the metadata database and decrypt them before establishing a connection.

**Security and Context Entity Map**
```mermaid
classDiagram
    class ConnectionInfoAspect {
        <<Annotation>>
    }
    class ConnectionInfoHandler {
        +connectionInfoHandler(ProceedingJoinPoint)
        +toInfo(dataSourceId) ConnectInfo
    }
    class Chat2DBContext {
        +putContext(ConnectInfo)
        +getContext() ConnectInfo
        +removeContext()
    }
    class ConnectInfo {
        +String url
        +String password
        +DriverConfig driverConfig
    }
    class DesUtil {
        +encrypt(String)
        +decrypt(String)
    }

    ConnectionInfoHandler ..> ConnectionInfoAspect : handles
    ConnectionInfoHandler --> Chat2DBContext : populates
    Chat2DBContext --> ConnectInfo : holds
    ConnectionInfoHandler ..> DesUtil : uses for decryption
```
Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/aspect/ConnectionInfoHandler.java:28-66](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/aspect/ConnectionInfoHandler.java:68-103]()

---

## JDBC Utilities

`JdbcUtils` provides static helper methods for common JDBC tasks:
- **`testConnect`**: Performs the full handshake (SSH + JDBC) to verify connectivity [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:145-196]().
- **`resolveDataType`**: Maps JDBC `java.sql.Types` to Chat2DB's internal `DataTypeEnum` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:61-115]().
- **`parse2DruidDbType`**: Converts Chat2DB database type strings to Druid `DbType` for SQL parsing [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:40-52]().

Sources: [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:30-196]()

---

# Page: Backend Server Architecture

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

# Page: SPI (Service Provider Interface) Layer

# SPI (Service Provider Interface) Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/ClickHouseDBManage.java](chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/ClickHouseDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/DB2DBManage.java](chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/DB2DBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/DMDBManage.java](chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/DMDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/H2DBManage.java](chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/H2DBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/KingBaseDBManage.java](chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/KingBaseDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/MariaDBManage.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/MariaDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlDBManage.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/MysqlValueProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/MysqlValueProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/factory/MysqlValueProcessorFactory.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/factory/MysqlValueProcessorFactory.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlDecimalProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlDecimalProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlGeometryProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlGeometryProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlTimestampProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlTimestampProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlYearProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlYearProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/template/MysqlDmlValueTemplate.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/template/MysqlDmlValueTemplate.java)
- [chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/OceanBaseDBManage.java](chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/OceanBaseDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/OracleDBManage.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/OracleDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/OracleValueProcessor.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/OracleValueProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/factory/OracleValueProcessorFactory.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/factory/OracleValueProcessorFactory.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/sub/OracleLongRawProcessor.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/sub/OracleLongRawProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLDBManage.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/SqliteDBManage.java](chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/SqliteDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/SqlServerDBManage.java](chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/SqlServerDBManage.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/DataSource.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/DataSource.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/SchemaQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/SchemaQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DatabaseService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DatabaseService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DatabaseServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DatabaseServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/H2Functions.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/H2Functions.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/H2Triggers.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/H2Triggers.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/PinServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/PinServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ProcedureServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ProcedureServiceTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/EasyIntegerUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/EasyIntegerUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/DatabaseController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/DatabaseController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SchemaController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SchemaController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/ColumnRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/ColumnRequest.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/DBManage.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/DBManage.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/BaseValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/BaseValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultDBManage.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultDBManage.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/AsyncCall.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/AsyncCall.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/AsyncContext.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/AsyncContext.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Database.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Database.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Function.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Function.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/JDBCDataValue.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/JDBCDataValue.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Procedure.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Procedure.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Schema.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Schema.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Table.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Table.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/TableIndexColumn.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/TableIndexColumn.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectInfo.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/Holder.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/Holder.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/ResultSetUtils.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/ResultSetUtils.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SplitSqlString.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SplitSqlString.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlStatementIterator.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlStatementIterator.java)

</details>



The `chat2db-spi` module defines the core abstractions and execution pipeline that allow Chat2DB to interact with diverse database engines in a unified manner. It provides the interfaces for metadata extraction, SQL building, connection management, and data type processing, which are implemented by specific database plugins.

## Core SPI Interfaces

The SPI layer is built around several key interfaces that define the lifecycle and capabilities of a database provider.

| Interface | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `Plugin` | Entry point for a database implementation. | `getMetaData()`, `getDBConfig()`, `getDBManage()` |
| `MetaData` | Fetches structural information (Tables, Columns, etc.). | `databases()`, `tables()`, `columns()`, `tableDDL()` |
| `SqlBuilder` | Generates dialect-specific DDL/DML statements. | `buildCreateTableSql()`, `buildModifyColumnSql()` |
| `DBManage` | Administrative operations and lifecycle management. | `getConnection()`, `dropDatabase()`, `exportDatabase()` |
| `CommandExecutor` | Low-level execution of SQL commands. | `execute()`, `executeUpdate()` |
| `ValueProcessor` | Handles data conversion between JDBC and Chat2DB. | `getJdbcValue()`, `getDisplayValue()` |

### Interface Relationships
The following diagram illustrates how these interfaces collaborate to fulfill a request.

**Title: SPI Interface Interaction Map**
```mermaid
graph TD
    subgraph "Service_Provider_Interface"
        "Plugin[Plugin]" --> "MetaData[MetaData]"
        "Plugin[Plugin]" --> "DBManage[DBManage]"
        "MetaData[MetaData]" --> "SqlBuilder[SqlBuilder]"
        "MetaData[MetaData]" --> "ValueProcessor[ValueProcessor]"
        "MetaData[MetaData]" --> "CommandExecutor[CommandExecutor]"
    end

    subgraph "Implementation_Example_PostgreSQL"
        "PostgreSQLPlugin[PostgreSQLPlugin]" -- "implements" --> "Plugin"
        "PostgreSQLMetaData[PostgreSQLMetaData]" -- "implements" --> "MetaData"
        "PostgreSQLDBManage[PostgreSQLDBManage]" -- "implements" --> "DBManage"
    end
```
**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java:16-250](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/Plugin.java:1-20](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/DBManage.java:1-100]()

## SQLExecutor & Execution Pipeline

`SQLExecutor` is a singleton class that serves as the primary engine for executing SQL through JDBC. It handles result set transformation, pagination injection, and resource management.

### Key Features
*   **Result Transformation:** Converts `ResultSet` into `ExecuteResult` objects containing headers and string-based rows [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:41-127]().
*   **Pagination Injection:** Automatically wraps queries with dialect-specific pagination logic (e.g., `LIMIT/OFFSET`) when `offset` and `count` parameters are provided [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:189-220]().
*   **CHAT2DB_AUTO_ROW_ID:** Injects a virtual column to uniquely identify rows in result sets that lack a primary key, enabling frontend data editing [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:15-16]().

**Title: SQL Execution Data Flow**
```mermaid
sequenceDiagram
    participant DS as DatabaseService
    participant CTX as Chat2DBContext
    participant EXE as SQLExecutor
    participant JDBC as JDBC_Driver

    DS->>CTX: getConnection()
    CTX->>EXE: execute(sql, connection, ...)
    EXE->>EXE: parseSql(sql)
    EXE->>EXE: injectPagination()
    EXE->>JDBC: createStatement()
    JDBC->>EXE: ResultSet
    EXE->>EXE: generateHeaderList()
    EXE->>EXE: JDBCDataValue Transformation
    EXE->>DS: ExecuteResult
```
**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:56-127](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java:81-110]()

## Context & Connection Management

### Chat2DBContext
A thread-local utility that maintains the `ConnectInfo` for the current request. It acts as a registry for all loaded plugins via `ServiceLoader` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java:25-39]().

*   `putContext(ConnectInfo info)`: Initializes the thread-local state [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java:138-144]().
*   `getConnection()`: Retrieves a connection from the `ConnectionPool` based on the current context [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java:81-110]().

### ConnectInfo
An object containing all necessary parameters to establish a session, including JDBC URL, credentials, SSH tunnel configuration, and driver configurations [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectInfo.java:1-50]().

**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java:25-163]()

## Base Implementations

To simplify plugin development, the SPI layer provides default implementations that use standard JDBC metadata.

### DefaultMetaService
Implements `MetaData` using standard `java.sql.DatabaseMetaData`. Plugins like PostgreSQL extend this and override specific methods (like `tableDDL`) where JDBC defaults are insufficient [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java:23-158]().

### DefaultDBManage
Provides a base for administrative tasks. It handles SSH tunnel setup via `SSHManager` before establishing the JDBC connection [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultDBManage.java:53-88](). It also provides a template for data export [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultDBManage.java:173-182]().

**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java:23-158](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultDBManage.java:31-200]()

## Value Processing Logic

The `ValueProcessor` and `ValueHandler` interfaces manage how database-specific types (like Oracle's `RAW` or MySQL's `YEAR`) are read from and written to the database.

*   **JDBCDataValue:** A wrapper around a specific cell in a `ResultSet`. It uses the `ValueProcessor` to determine the string representation for the frontend [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/JDBCDataValue.java:1-30]().
*   **BaseValueProcessor:** Provides default logic for common types like `VARCHAR`, `NUMBER`, and `DATE` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/BaseValueProcessor.java:1-50]().

**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java:1-20](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/BaseValueProcessor.java:1-50]()

---

# Page: Database Plugin System

# Database Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/ClickHouseMetaData.java](chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/ClickHouseMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/builder/ClickHouseSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/builder/ClickHouseSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/clickhouse.json](chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/clickhouse.json)
- [chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/DB2MetaData.java](chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/DB2MetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/builder/DB2SqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/builder/DB2SqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/db2.json](chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/db2.json)
- [chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/type/DB2ColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/type/DB2ColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/DMMetaData.java](chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/DMMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/builder/DMSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/builder/DMSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/dm.json](chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/dm.json)
- [chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/type/DMColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/type/DMColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/H2Meta.java](chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/H2Meta.java)
- [chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/h2.json](chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/h2.json)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/HiveCommandExecutor.java](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/HiveCommandExecutor.java)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/HiveDBManage.java](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/HiveDBManage.java)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/HiveMetaData.java](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/HiveMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/builder/HiveSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/builder/HiveSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/hive.json](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/hive.json)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/type/HiveColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/type/HiveColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/type/HiveIndexTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/type/HiveIndexTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/KingBaseMetaData.java](chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/KingBaseMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/builder/KingBaseSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/builder/KingBaseSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/kingbase.json](chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/kingbase.json)
- [chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/type/KingBaseColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/type/KingBaseColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/pom.xml](chat2db-server/chat2db-plugins/chat2db-mariadb/pom.xml)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/MariaDBMetaData.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/MariaDBMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/mariadb.json](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/mariadb.json)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/MariaDBValueProcessor.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/MariaDBValueProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/factory/MariaDBValueProcessorFactory.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/factory/MariaDBValueProcessorFactory.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBBitProcessor.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBBitProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBGeometryProcessor.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBGeometryProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBTimestampProcessor.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBTimestampProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBYearProcessor.java](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/value/sub/MariaDBYearProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mongodb/src/main/java/ai/chat2db/plugin/mongodb/mongodb.json](chat2db-server/chat2db-plugins/chat2db-mongodb/src/main/java/ai/chat2db/plugin/mongodb/mongodb.json)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlMetaData.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/builder/MysqlSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/builder/MysqlSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/mysql.json](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/mysql.json)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlIndexTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlIndexTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/MysqlValueProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/MysqlValueProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/factory/MysqlValueProcessorFactory.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/factory/MysqlValueProcessorFactory.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlDecimalProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlDecimalProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlGeometryProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlGeometryProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlTimestampProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlTimestampProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlYearProcessor.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/sub/MysqlYearProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/template/MysqlDmlValueTemplate.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/value/template/MysqlDmlValueTemplate.java)
- [chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/oceanbase.json](chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/oceanbase.json)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/OracleMetaData.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/OracleMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/builder/OracleSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/builder/OracleSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/oracle.json](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/oracle.json)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/type/OracleColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/type/OracleColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/type/OracleIndexTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/type/OracleIndexTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/OracleValueProcessor.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/OracleValueProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/factory/OracleValueProcessorFactory.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/factory/OracleValueProcessorFactory.java)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/sub/OracleLongRawProcessor.java](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/value/sub/OracleLongRawProcessor.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLCharsetEnum.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLCharsetEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLCollationEnum.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLCollationEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLIndexTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/type/PostgreSQLIndexTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-presto/src/main/java/ai/chat2db/plugin/presto/presto.json](chat2db-server/chat2db-plugins/chat2db-presto/src/main/java/ai/chat2db/plugin/presto/presto.json)
- [chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/SqliteMetaData.java](chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/SqliteMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/builder/SqliteBuilder.java](chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/builder/SqliteBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/type/SqliteColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/type/SqliteColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/type/SqliteIndexTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-sqlite/src/main/java/ai/chat2db/plugin/sqlite/type/SqliteIndexTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/pom.xml](chat2db-server/chat2db-plugins/chat2db-sqlserver/pom.xml)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/SqlServerMetaData.java](chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/SqlServerMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/builder/SqlServerSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/builder/SqlServerSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/sqlserver.json](chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/sqlserver.json)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/type/SqlServerColumnTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/type/SqlServerColumnTypeEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/type/SqlServerIndexTypeEnum.java](chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/type/SqlServerIndexTypeEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/EasyStringUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/EasyStringUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/data/sql/SqlDataExporter.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/data/sql/SqlDataExporter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/IndexRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/IndexRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/TableRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/TableRequest.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ColumnBuilder.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ColumnBuilder.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/SqlBuilder.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/SqlBuilder.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/BaseValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/BaseValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultSqlBuilder.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultSqlBuilder.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/ColumnType.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/ColumnType.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/JDBCDataValue.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/JDBCDataValue.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/TableColumn.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/TableColumn.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/TableIndex.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/TableIndex.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlUtils.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlUtils.java)

</details>



The Database Plugin System in Chat2DB is a Service Provider Interface (SPI) based architecture that allows the application to support multiple database engines (MySQL, PostgreSQL, Oracle, SQL Server, etc.) through a unified set of interfaces. Each database type is implemented as a standalone plugin that provides metadata extraction, SQL dialect generation, and data type handling.

## Plugin Architecture Overview

The system relies on the `chat2db-spi` module which defines the core interfaces. Database-specific plugins (located in `chat2db-plugins`) implement these interfaces to provide specialized behavior.

### Core Interface Components
*   **`MetaData`**: Responsible for retrieving database schema information (tables, columns, indexes, functions, procedures) using JDBC or database-specific system views [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java:9-11]().
*   **`SqlBuilder`**: Generates DDL and DML statements tailored to the specific database dialect [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/SqlBuilder.java:1-10]().
*   **`ValueProcessor`**: Handles the transformation of raw JDBC results into strings or specific formats based on the database's unique data types [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java:1-10]().
*   **`DBManage`**: Manages the lifecycle of database-specific operations, such as connection validation or specific session settings.

### Data Flow: Natural Language to Execution
The following diagram illustrates how a user request flows through the SPI layer to a specific plugin implementation.

**Plugin Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input (Natural Language)"] --> B["AI Service (SQL Generation)"]
    end

    subgraph "Code Entity Space (chat2db-spi)"
        B --> C["SQLExecutor.execute()"]
        C --> D["Chat2DBContext.getMetaData()"]
        C --> E["Chat2DBContext.getSqlBuilder()"]
    end

    subgraph "Plugin Implementation (e.g., chat2db-mysql)"
        D --> F["MysqlMetaData"]
        E --> G["MysqlSqlBuilder"]
        F --> H["INFORMATION_SCHEMA Queries"]
        G --> I["MySQL Dialect SQL"]
    end

    I --> J["JDBC Driver"]
    H --> J
```
**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:178-186](), [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlMetaData.java:23-30](), [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/builder/MysqlSqlBuilder.java:20-25]().

---

## MetaData Implementations

Each plugin extends `DefaultMetaService` to implement `MetaData`. While `DefaultMetaService` provides standard JDBC-based metadata retrieval [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java:23-25](), most plugins override these methods to use high-performance system catalog queries.

### Comparison of MetaData Retrieval
| Database | Table List Strategy | DDL Retrieval Strategy |
| :--- | :--- | :--- |
| **MySQL** | Query `INFORMATION_SCHEMA.TABLES` [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlMetaData.java:34-38]() | `SHOW CREATE TABLE` [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlMetaData.java:66-67]() |
| **Oracle** | Standard JDBC `tables()` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java:48-50]() | `dbms_metadata.get_ddl` [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/OracleMetaData.java:33-33]() |
| **PostgreSQL**| Query `pg_database` [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java:37-37]() | Custom function `pg_get_tabledef` [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java:109-111]() |
| **SQL Server**| Query `sys.tables` [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/SqlServerMetaData.java:95-95]() | Custom function `ufn_GetCreateTableScript` [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/SqlServerMetaData.java:48-74]() |

**Sources:** [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/MysqlMetaData.java](), [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/OracleMetaData.java](), [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java]().

---

## SqlBuilder Dialect Implementations

`SqlBuilder` is responsible for generating the SQL required to modify the database schema. It handles the differences in syntax for adding columns, renaming tables, and creating indexes.

### Table Modification Logic
The `buildModifyTaleSql` method (e.g., in `MysqlSqlBuilder`) compares an `oldTable` and `newTable` object to generate a single `ALTER TABLE` statement containing multiple clauses like `RENAME TO`, `COMMENT`, and column changes [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/builder/MysqlSqlBuilder.java:87-105]().

**SQL Generation Mapping**
```mermaid
classDiagram
    class SqlBuilder {
        <<interface>>
        +buildCreateTableSql(Table)
        +buildModifyTaleSql(oldTable, newTable)
        +pageLimit(sql, offset, pageNo, pageSize)
    }
    class DefaultSqlBuilder {
        +buildTableQuerySql()
        +buildOrderBySql()
    }
    class MysqlSqlBuilder {
        +buildCreateTableSql()
        +buildModifyTaleSql()
    }
    class OracleSqlBuilder {
        +buildCreateTableSql()
    }

    SqlBuilder <|.. DefaultSqlBuilder
    DefaultSqlBuilder <|-- MysqlSqlBuilder
    DefaultSqlBuilder <|-- OracleSqlBuilder
```
**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultSqlBuilder.java:28-30](), [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/builder/MysqlSqlBuilder.java:20-22]().

---

## Column and Index Type Systems

Plugins define supported data types and index types using Enums that implement `ColumnBuilder`.

### MysqlColumnTypeEnum
This enum defines the properties of MySQL types, such as whether they support length, scale, or auto-increment [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlColumnTypeEnum.java:15-115](). It also provides the logic to build the column definition string:
*   **`buildCreateColumnSql`**: Assembles the column name, data type, charset, nullability, and comments into a SQL fragment [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlColumnTypeEnum.java:142-168]().

### Index Handling
Index types are handled similarly. For instance, `MysqlIndexTypeEnum` maps logical index types (Normal, Unique, Fulltext) to MySQL-specific syntax [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/builder/MysqlSqlBuilder.java:43-52]().

**Sources:** [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlColumnTypeEnum.java](), [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/builder/MysqlSqlBuilder.java]().

---

## ValueProcessor and Data Handling

To handle the diversity of JDBC return types across different databases, the system uses a `ValueProcessor` factory pattern.

1.  **`JDBCDataValue`**: A wrapper around `java.sql.ResultSet` and `ResultSetMetaData` for a specific column [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:114-114]().
2.  **`ValueProcessor`**: Implementations like `MysqlValueProcessor` define how to extract values. For example, `MysqlYearProcessor` handles the specific logic for the MySQL `YEAR` type.
3.  **`SQLExecutor` Integration**: During execution, the `SQLExecutor` iterates through rows and applies the `ValueProcessor` to each cell [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:111-118]().

### Execution Pipeline
```mermaid
sequenceDiagram
    participant SQLE as SQLExecutor
    participant JDBC as JDBC ResultSet
    participant VP as ValueProcessor (Plugin)
    
    SQLE->>JDBC: rs.next()
    loop For each column
        SQLE->>JDBC: Get Metadata (Type/Name)
        SQLE->>VP: process(JDBCDataValue)
        VP->>JDBC: rs.getObject(i) / rs.getString(i)
        VP-->>SQLE: String representation
    end
    SQLE-->>User: Row Data List
```
**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:88-127]().

---

## SQL Utilities and Dialect Detection

The `SqlUtils` class provides critical shared logic for the plugin system:
*   **`buildCanEditResult`**: Uses `JSqlParser` to determine if a query result set is editable (i.e., it maps to a single table without complex joins or aggregations) [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlUtils.java:42-91]().
*   **`parse`**: Splits multi-statement SQL strings into individual commands based on the `DbType` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlUtils.java:128-152]().
*   **`getTableName`**: Extracts the primary table name from a `SELECT` statement to facilitate metadata lookups [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlUtils.java:101-112]().

**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlUtils.java]().

---

# Page: Domain Layer & Data Persistence

# Domain Layer & Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-server/chat2db-plugins/pom.xml](chat2db-server/chat2db-plugins/pom.xml)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/DataSource.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/DataSource.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/DataSourceAccess.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/DataSourceAccess.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/DlExecuteParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/DlExecuteParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/SchemaQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/SchemaQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/SelectResultOperation.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/SelectResultOperation.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TablePageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TablePageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TableQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TableQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TableVectorParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TableVectorParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/UpdateSelectResultParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/UpdateSelectResultParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DataSourcePageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DataSourcePageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/access/DataSourceAccessComprehensivePageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/access/DataSourceAccessComprehensivePageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/access/DataSourceAccessSelector.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/access/DataSourceAccessSelector.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/message/MessageCreateParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/message/MessageCreateParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/TeamPageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/TeamPageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/user/UserPageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/user/UserPageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceAccessService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceAccessService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DatabaseService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DatabaseService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DlTemplateService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DlTemplateService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TableService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TableService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/WebhookSender.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/WebhookSender.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/pom.xml](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/pom.xml)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/cache/CacheKey.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/cache/CacheKey.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/cache/CacheManage.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/cache/CacheManage.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/CommandConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/CommandConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceAccessConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceAccessConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TableConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TableConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamUserConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamUserConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/enums/ExternalNotificationTypeEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/enums/ExternalNotificationTypeEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ConsoleServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ConsoleServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceAccessServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceAccessServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DatabaseServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DatabaseServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/BaseWebhookSender.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/BaseWebhookSender.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/DingTalkWebhookSender.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/DingTalkWebhookSender.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/LarkWebhookSender.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/LarkWebhookSender.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/WeComWebhookSender.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/notification/WeComWebhookSender.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableCacheDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableCacheDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableCacheVersionDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableCacheVersionDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DataSourceAccessCustomMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DataSourceAccessCustomMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DataSourceCustomMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DataSourceCustomMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TableCacheMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TableCacheMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TableCacheVersionMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TableCacheVersionMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/DataSourceAccessCustomMapper.xml](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/DataSourceAccessCustomMapper.xml)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/DataSourceCustomMapper.xml](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/DataSourceCustomMapper.xml)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TableCacheMapper.xml](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TableCacheMapper.xml)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TableCacheVersionMapper.xml](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TableCacheVersionMapper.xml)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/WebhookServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/WebhookServiceTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/enums/WhiteListTypeEnum.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/enums/WhiteListTypeEnum.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/EasyLambdaQueryWrapper.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/EasyLambdaQueryWrapper.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/EasySqlUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/EasySqlUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceQueryRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceQueryRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/driver/JdbcDriverController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/driver/JdbcDriverController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/driver/request/JdbcDriverRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/driver/request/JdbcDriverRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/DatabaseController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/DatabaseController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDdlController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDdlController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SchemaController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SchemaController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/SelectResultUpdateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/SelectResultUpdateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/TableBriefQueryRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/TableBriefQueryRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/vo/ExecuteResultVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/vo/ExecuteResultVO.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/enums/DataTypeEnum.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/enums/DataTypeEnum.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Command.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Command.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/ExecuteResult.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/ExecuteResult.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Header.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Header.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectInfo.java)

</details>



The Domain Layer in Chat2DB serves as the core business logic hub, bridging the gap between REST controllers and the low-level SPI (Service Provider Interface). It handles data persistence, business rule validation, metadata caching, and orchestrates database operations across various dialects.

## Module Structure

The `chat2db-server-domain` module is divided into three primary sub-modules:
1.  **api**: Defines the service interfaces and parameter models used across the system.
2.  **core**: Contains the concrete implementations of business services.
3.  **repository**: Manages data persistence using MyBatis Plus, targeting an embedded H2 database for local metadata and configuration.

### Data Flow and Code Entity Mapping

The following diagram illustrates how natural language requests for data operations flow through the domain layer to the persistence and SPI layers.

**Request Flow: NL Space to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'Execute this SQL and show results'"]
    end

    subgraph "Domain Core Space (Code Entities)"
        DML_CTRL["RdbDmlController"]
        DL_SVC["DlTemplateServiceImpl"]
        CMD_CONV["CommandConverter"]
        C2DB_CTX["Chat2DBContext"]
    end

    subgraph "Persistence & SPI Space"
        REPO["DataSourceMapper (H2)"]
        SPI_EXEC["CommandExecutor (SPI)"]
    end

    REQ --> DML_CTRL
    DML_CTRL -->|"/execute"| DL_SVC
    DL_SVC -->|param2model| CMD_CONV
    DL_SVC -->|getMetaData| C2DB_CTX
    DL_SVC -->|execute| SPI_EXEC
    DML_CTRL -.->|get connection info| REPO
```
**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlController.java:70-75](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java:59-64]()

---

## Key Service Implementations

### TableServiceImpl
Handles table-level metadata operations, including querying table structures, generating DDL, and managing table caches. It interacts with the `MetaData` SPI to fetch real-time database information.

*   **Key Functions**:
    *   `showCreateTable`: Retrieves the DDL for a specific table [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java:82-86]().
    *   `buildSql`: Compares `oldTable` and `newTable` objects to generate `CREATE` or `ALTER` SQL statements via `SqlBuilder` [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java:159-171]().
    *   `query`: Fetches a table's detailed structure, including columns and indexes, and identifies primary keys [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java:108-121]().

### DatabaseServiceImpl
Manages database and schema-level operations, including listing available databases and schemas for a given connection.

*   **Caching Strategy**: Uses `CacheManage` to store database and schema lists, keyed by `dataSourceId`, to reduce overhead on the target database [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DatabaseServiceImpl.java:45-52]().
*   **Metadata Orchestration**: The `queryDatabaseSchema` method uses a `CountDownLatch` and multi-threading to concurrently fetch schemas for all databases in a data source [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DatabaseServiceImpl.java:103-138]().

### DlTemplateServiceImpl (Data Layer Template)
Responsible for executing SQL commands (DML/DQL) and processing the results. It acts as the primary executor for the SQL Console.

*   **Execution Pipeline**:
    1.  Converts `DlExecuteParam` to a `Command` model [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java:61]().
    2.  Invokes `CommandExecutor.execute` from the SPI layer [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java:62]().
    3.  Rebuilds result headers to include column metadata (e.g., if a column is editable) [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java:66-82]().
*   **Pagination & Counting**: Implements SQL count logic by parsing the statement with Druid's `PagerUtils` to generate a count query [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java:122-134]().

### DataSourceServiceImpl
Manages the lifecycle of database connections (Data Sources) stored in the local H2 metadata store.

*   **Pre-warming**: Upon creation of a data source, it performs "pre-warming" by establishing a test connection and fetching the database list to populate the cache [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:112-132]().
*   **Permission Checks**: Validates user ownership or shared access before allowing updates or deletions [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:135-137]().

**Sources:** [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DatabaseServiceImpl.java](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DlTemplateServiceImpl.java](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java]()

---

## Data Persistence & Repository

Chat2DB uses an embedded H2 database to persist application-level metadata, such as connection details, saved SQL consoles, and user preferences.

### MyBatis Mapper Patterns
The repository layer utilizes MyBatis Plus for standard CRUD operations and custom XML mappers for complex permission-based queries.

*   **Permission-based Filtering**: `DataSourceCustomMapper.xml` implements logic to filter data sources based on whether they are `PRIVATE` (owned by user) or `SHARED` (accessible via `TEAM` or `USER` assignments) [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/DataSourceCustomMapper.xml:5-31]().
*   **Entity Model**: Entities like `DataSourceDO` and `TableCacheDO` represent the schema of the local H2 database [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java:11-14]().

### Metadata and Table Cache
To improve UI responsiveness, Chat2DB caches remote database metadata locally.

*   **Table Cache**: Managed via `TableCacheMapper` and `TableCacheVersionMapper`. This allows the system to track changes in the remote schema without full re-scans [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java:64-75]().
*   **Cache Management**: The `CacheManage` utility provides a unified interface for both memory-based and persistence-backed caching, using keys generated by `CacheKey` [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/cache/CacheKey.java:1-10]().

### Persistence Code Mapping

**Persistence Entity to Database Table Mapping**
```mermaid
graph LR
    subgraph "Repository Entity Model"
        DS_DO["DataSourceDO"]
        DS_ACC_DO["DataSourceAccessDO"]
        T_CACHE_DO["TableCacheDO"]
    end

    subgraph "H2 Metadata Database"
        DS_TBL[("DATA_SOURCE")]
        DS_ACC_TBL[("DATA_SOURCE_ACCESS")]
        T_CACHE_TBL[("TABLE_CACHE")]
    end

    subgraph "Mappers (MyBatis)"
        DS_MAP["DataSourceMapper"]
        DS_CUST_MAP["DataSourceCustomMapper"]
    end

    DS_DO --> DS_MAP
    DS_MAP --> DS_TBL
    DS_CUST_MAP -->|Permission Query| DS_TBL
    DS_CUST_MAP -->|Permission Query| DS_ACC_TBL
    DS_ACC_DO --> DS_ACC_TBL
    T_CACHE_DO --> T_CACHE_TBL
```
**Sources:** [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/DataSourceCustomMapper.xml](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:71-89]()

---

## Chat2DBContext and Connection Handling

The `Chat2DBContext` is a thread-local utility that holds the current connection context (`ConnectInfo`). It ensures that domain services can access the correct database connection and metadata SPI for the current request.

*   **Context Management**: `putContext` initializes the thread-local with `ConnectInfo`, and `removeContext` ensures clean-up and returns the connection to the `ConnectionPool` [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java:138-157]().
*   **Dynamic SPI Resolution**: Methods like `getMetaData()` and `getSqlBuilder()` dynamically resolve the correct plugin implementation based on the `dbType` stored in the current context [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java:58-67]().

**Sources:** [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/Chat2DBContext.java](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectInfo.java]()

---

# Page: REST API Controllers

# REST API Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG_CN.md](CHANGELOG_CN.md)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.less](chat2db-client/src/components/SearchResult/components/TableBox/index.less)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx](chat2db-client/src/components/SearchResult/components/TableBox/index.tsx)
- [chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts](chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts)
- [chat2db-server/chat2db-plugins/chat2db-mongodb/src/main/java/ai/chat2db/plugin/mongodb/MongodbMetaData.java](chat2db-server/chat2db-plugins/chat2db-mongodb/src/main/java/ai/chat2db/plugin/mongodb/MongodbMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/OceanBaseMetaData.java](chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/OceanBaseMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportFileSuffix.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportFileSuffix.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportSizeEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportSizeEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportTypeEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportTypeEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TableVectorParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/TableVectorParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DatabaseExportDataParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DatabaseExportDataParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationPageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationPageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationSavedParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationSavedParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationUpdateParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/operation/OperationUpdateParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/FunctionService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/FunctionService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/OperationLogService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/OperationLogService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/OperationService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/OperationService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/ProcedureService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/ProcedureService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TableService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TableService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TriggerService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TriggerService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/ViewService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/ViewService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/OperationConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/OperationConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/OperationLogConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/OperationLogConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TableConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TableConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/FunctionServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/FunctionServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/OperationServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/OperationServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ProcedureServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ProcedureServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TriggerServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TriggerServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ViewServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ViewServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java)
- [chat2db-server/chat2db-server-test/pom.xml](chat2db-server/chat2db-server-test/pom.xml)
- [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SQLParseTest.java](chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SQLParseTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/enums/WhiteListTypeEnum.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/enums/WhiteListTypeEnum.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/ActionResult.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/ActionResult.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/DataResult.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/DataResult.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/ListResult.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/ListResult.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/PageResult.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/PageResult.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/web/WebPageResult.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/result/web/WebPageResult.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ParamBusinessException.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ParamBusinessException.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/operation/saved/OperationSavedController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/operation/saved/OperationSavedController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/operation/saved/request/BatchTabCloseRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/operation/saved/request/BatchTabCloseRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/operation/saved/request/OperationQueryRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/operation/saved/request/OperationQueryRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/FunctionController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/FunctionController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/ProcedureController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/ProcedureController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDdlController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDdlController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TriggerController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TriggerController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/ViewController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/ViewController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DataExportRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DataExportRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DatabaseExportDataRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DatabaseExportDataRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/sql/SqlController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/sql/SqlController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/sql/request/SqlFormatRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/sql/request/SqlFormatRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java)
- [chat2db-server/chat2db-spi/pom.xml](chat2db-server/chat2db-spi/pom.xml)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java)

</details>



The REST API layer serves as the entry point for the Chat2DB frontend and external clients, orchestrating requests to domain services and the database SPI (Service Provider Interface). This layer handles connection context injection, request validation, and conversion between web-layer DTOs and domain-layer parameters.

## RDB Metadata Controllers

These controllers manage Relational Database (RDB) objects. Most are annotated with `@ConnectionInfoAspect`, which ensures that the database connection context (DataSource, Database name, and Schema name) is correctly initialized in `Chat2DBContext` before the method executes [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:34-36]().

### TableController
Manages table-level operations including listing, column/index retrieval, and DDL generation.
*   **Key Functions**:
    *   `list`: Returns a paginated list of tables for a specific database/schema [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:59-82]().
    *   `query`: Retrieves full table details including columns and indexes by calling `tableService.query` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:187-196]().
    *   `export`: Generates the `CREATE TABLE` DDL statement [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:153-157]().
    *   `buildSql`: Calculates the SQL diff between an old table structure and a new one for visual editing [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:198-208]().

### Specialized Metadata Controllers
Chat2DB provides dedicated controllers for various database object types, typically following a pattern of `list` and `detail` (or `export`) endpoints.

| Controller | Purpose | Key Service Dependency |
| :--- | :--- | :--- |
| `ViewController` | Manages database views. | `ViewService` |
| `ProcedureController` | Manages stored procedures. | `ProcedureService` |
| `FunctionController` | Manages database functions. | `FunctionService` |
| `TriggerController` | Manages database triggers. | `TriggerService` |
| `SequenceController` | Manages sequences (e.g., Oracle/PostgreSQL). | `SequenceService` |

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:1-208](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/ViewController.java:1-30](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/ProcedureController.java:1-30]()

---

## Data Manipulation & Execution

### RdbDmlController & RdbDdlController
These controllers handle the execution of SQL scripts. `RdbDmlController` focuses on Data Manipulation (SELECT, INSERT, UPDATE, DELETE), while `RdbDdlController` handles structural changes.

### RdbDmlExportController
Handles the transformation of query results into downloadable files.
*   **Export Types**: Supports `CSV` and `INSERT` statement formats [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:85-118]().
*   **Logic**: It uses `SQLExecutor` to stream results from the database and `EasyExcel` for CSV generation [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:128-141]().

### WsServer (WebSocket)
For long-running SQL executions, Chat2DB uses a WebSocket server (`WsServer`) to push execution progress and results asynchronously to the frontend, preventing HTTP timeouts for complex queries.

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:83-156](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java:1-50]()

---

## Console Persistence & Data Sources

### OperationSavedController
Manages the "Saved Console" feature in the workspace. It allows users to persist SQL snippets and editor tabs.
*   **Functions**: `create`, `update`, `delete`, and `list` for saved operations [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/operation/saved/OperationSavedController.java:1-60]().

### DataSourceController
Manages the lifecycle of database connections (DataSources).
*   **Connection Testing**: Invokes `JdbcUtils.testConnect` to validate credentials and connectivity [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java:145-174]().
*   **Driver Management**: Handles custom JDBC driver uploads and configuration.

---

## Data Flow: Web to SPI

The following diagram illustrates how a metadata request (e.g., "Get Tables") flows from the REST Controller through the Domain layer to the SPI implementation.

**Metadata Request Flow**
```mermaid
sequenceDiagram
    participant C as TableController
    participant S as TableServiceImpl
    participant CTX as Chat2DBContext
    participant SPI as PostgreSQLMetaData
    participant JDBC as SQLExecutor

    C->>C: @ConnectionInfoAspect (Injects Connection)
    C->>S: pageQuery(queryParam, selector)
    S->>CTX: getMetaData()
    S->>SPI: tables(connection, db, schema, name)
    SPI->>JDBC: execute(connection, "SELECT datname...", mapper)
    JDBC-->>SPI: ResultSet
    SPI-->>S: List<Table>
    S-->>C: PageResult<Table>
    C-->>C: rdbWebConverter.tableDto2vo()
```
**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:60-82](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TableServiceImpl.java:108-121](), [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java:36-55]()

---

## Entity Mapping Space

This diagram bridges the REST Controller request models to the internal SPI models.

**Request to SPI Model Mapping**
```mermaid
graph LR
    subgraph "Web Layer (DTOs)"
        TBR["TableBriefQueryRequest"]
        TDR["TableDetailQueryRequest"]
        DER["DdlExportRequest"]
    end

    subgraph "Domain Layer (Params)"
        TQP["TableQueryParam"]
        SCTP["ShowCreateTableParam"]
    end

    subgraph "SPI Layer (Models)"
        TM["Table"]
        TC["TableColumn"]
        TI["TableIndex"]
    end

    TBR -- "rdbWebConverter" --> TQP
    TDR -- "rdbWebConverter" --> TQP
    DER -- "rdbWebConverter" --> SCTP
    TQP -- "TableService" --> TM
    TM --> TC
    TM --> TI
```

### Mapping Implementation Details
The conversion between web requests and domain parameters is handled by `RdbWebConverter`, a MapStruct-based mapper.

*   **Request Conversion**: `tableRequest2param` converts `TableDetailQueryRequest` into `TableQueryParam` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java:73-73]().
*   **DDL Parameterization**: `ddlExport2showTableCreate` maps `DdlExportRequest` fields to `ShowCreateTableParam` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java:139-140]().
*   **Response Conversion**: `tableDto2vo` transforms the domain `Table` object into a `TableVO` for JSON serialization [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java:233-237]().

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java:1-253](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/TableController.java:108-113]()

---

# Page: AI Integration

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

# Page: AI Backend: ChatController & Provider Clients

# AI Backend: ChatController & Provider Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/Setting/AiSetting/aiTypeConfig.ts](chat2db-client/src/blocks/Setting/AiSetting/aiTypeConfig.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/AIConfig.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/AIConfig.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/AbstractParser.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/AbstractParser.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/PdfParse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/PdfParse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/client/AzureOpenAIClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/client/AzureOpenAIClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/client/AzureOpenAiStreamClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/client/AzureOpenAiStreamClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/interceptor/AzureHeaderAuthorizationInterceptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/interceptor/AzureHeaderAuthorizationInterceptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/listener/AzureOpenAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/listener/AzureOpenAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatChoice.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatChoice.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatCompletions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatCompletions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatCompletionsOptions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatCompletionsOptions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatMessage.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatMessage.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatRole.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChatRole.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChoice.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureChoice.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureCompletions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureCompletions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureCompletionsFinishReason.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/model/AzureCompletionsFinishReason.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/client/BaichuanAIClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/client/BaichuanAIClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/client/BaichuanAIStreamClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/client/BaichuanAIStreamClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/interceptor/BaichuanHeaderAuthorizationInterceptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/interceptor/BaichuanHeaderAuthorizationInterceptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/listener/BaichuanChatAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/listener/BaichuanChatAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatCompletions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatCompletions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatCompletionsOptions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatCompletionsOptions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatCompletionsUsage.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatCompletionsUsage.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatData.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatData.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatMessage.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/baichuan/model/BaichuanChatMessage.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/client/Chat2DBAIStreamClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/client/Chat2DBAIStreamClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/client/Chat2dbAIClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/client/Chat2dbAIClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/interceptor/Chat2dbHeaderAuthorizationInterceptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/interceptor/Chat2dbHeaderAuthorizationInterceptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/listener/Chat2dbAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/listener/Chat2dbAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/claude/listener/ClaudeAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/claude/listener/ClaudeAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatAIClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatAIClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatAIStreamClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatAIStreamClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatOpenAiApi.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/client/FastChatOpenAiApi.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbedding.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbedding.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbeddingResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/embeddings/FastChatEmbeddingResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/interceptor/FastChatHeaderAuthorizationInterceptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/interceptor/FastChatHeaderAuthorizationInterceptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/listener/FastChatAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/listener/FastChatAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatChoice.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatChoice.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatCompletions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatCompletions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatCompletionsFinishReason.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatCompletionsFinishReason.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatCompletionsOptions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/fastchat/model/FastChatCompletionsOptions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/openai/client/OpenAIClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/openai/client/OpenAIClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/openai/listener/OpenAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/openai/listener/OpenAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/client/RestAIClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/client/RestAIClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/client/RestAIStreamClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/client/RestAIStreamClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/listener/RestAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/listener/RestAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/model/RestAIChatCompletions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/rest/model/RestAIChatCompletions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/client/ZhipuChatAIClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/client/ZhipuChatAIClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/client/ZhipuChatAIStreamClient.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/client/ZhipuChatAIStreamClient.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/interceptor/ZhipuChatHeaderAuthorizationInterceptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/interceptor/ZhipuChatHeaderAuthorizationInterceptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/listener/ZhipuChatAIEventSourceListener.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/listener/ZhipuChatAIEventSourceListener.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/model/ZhipuChatBody.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/model/ZhipuChatBody.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/model/ZhipuChatCompletions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/model/ZhipuChatCompletions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/model/ZhipuChatCompletionsOptions.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/model/ZhipuChatCompletionsOptions.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/util/ZhipuUtils.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/zhipu/util/ZhipuUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AIConfigCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AIConfigCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/model/EsTableSchema.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/model/EsTableSchema.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/EsTableSchemaRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/EsTableSchemaRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/TableSchemaRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/TableSchemaRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/EsTableSchemaResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/EsTableSchemaResponse.java)

</details>



The AI Backend subsystem in Chat2DB manages the lifecycle of Natural Language to SQL (NL2SQL) requests, SQL explanation, and general AI-assisted database tasks. It implements a streaming pipeline using Server-Sent Events (SSE) and a multi-provider strategy pattern to support various LLM backends including OpenAI, Azure, Claude, and domestic Chinese models.

## ChatController SSE Pipeline

The `ChatController` serves as the primary entry point for AI interactions. It utilizes `SseEmitter` to provide real-time streaming responses to the frontend [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:69]().

### Request Handling Flow
1.  **Entry**: Requests arrive at `/api/ai/chat` via `chat()` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:185]().
2.  **Context Construction**: The controller retrieves conversation history and builds the prompt using `buildPrompt()` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:227]().
3.  **Strategy Selection**: `distributeAISql()` determines which AI provider client to invoke based on system configuration [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:374]().
4.  **Streaming**: The selected client initiates an asynchronous request to the LLM, and an `EventSourceListener` pipes the chunks back to the `SseEmitter`.

### Chat Pipeline Architecture
Title: Chat2DB AI Streaming Pipeline
```mermaid
graph TD
    subgraph "Web Layer"
        CC["ChatController"]
        SSE["SseEmitter"]
    end

    subgraph "Domain & Logic"
        BP["buildPrompt()"]
        DAI["distributeAISql()"]
        LC["LocalCache"]
    end

    subgraph "Provider Clients"
        OAI["OpenAIClient"]
        AZI["AzureOpenAIClient"]
        C2B["Chat2dbAIClient"]
        OTH["Other Providers (Claude, Zhipu, etc.)"]
    end

    CC --> BP
    BP --> DAI
    DAI --> LC
    DAI --> OAI
    DAI --> AZI
    DAI --> C2B
    DAI --> OTH
    
    OAI -.->|"EventSourceListener"| SSE
    AZI -.->|"AzureOpenAIEventSourceListener"| SSE
    C2B -.->|"Chat2dbAIEventSourceListener"| SSE
```
Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:185-450]()

## Prompt Construction & PromptType

Prompt construction is handled by `buildPrompt`, which adapts the user's message based on the `PromptType` enum [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:227]().

### PromptType Enum
The system categorizes AI requests to apply specific system prompts:
*   **NL2SQL**: Converts natural language to SQL queries.
*   **SQL_EXPLAIN**: Provides detailed explanations of existing SQL.
*   **SQL_OPTIMIZER**: Suggests performance improvements for queries.
*   **CHAT**: General conversation or database-related questions.

### Context Management
To maintain conversation state, `ChatController` uses a `LocalCache` (Guava-based) to store the last N messages per user (`uid`), limited by the `chatgpt.context.length` configuration [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:103]().

Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:227-310](), `PromptType.java`

## Provider Clients & Event Listeners

Chat2DB abstracts different LLM APIs through specific stream clients. Each client typically follows a singleton pattern for the `OkHttpClient` and uses a custom `EventSourceListener` to handle the streaming chunks.

### Client Implementation Matrix

| Provider | Client Class | Listener Class |
| :--- | :--- | :--- |
| **OpenAI** | `OpenAIClient` | `OpenAIEventSourceListener` |
| **Azure** | `AzureOpenAiStreamClient` | `AzureOpenAIEventSourceListener` |
| **Chat2DB AI** | `Chat2DBAIStreamClient` | `Chat2dbAIEventSourceListener` |
| **Baichuan** | `BaichuanAIStreamClient` | `BaichuanChatAIEventSourceListener` |
| **Zhipu** | `ZhipuChatAIStreamClient` | `ZhipuChatAIEventSourceListener` |

### Provider Interaction Diagram
Title: Provider Client and Event Listener Association
```mermaid
classDiagram
    class ChatController {
        +distributeAISql(ChatQueryRequest, SseEmitter, String)
    }
    class AzureOpenAiStreamClient {
        +streamCompletions(List~AzureChatMessage~, EventSourceListener)
    }
    class AzureOpenAIEventSourceListener {
        +onEvent(EventSource, String, String, String)
        +onFailure(EventSource, Throwable, Response)
    }
    class Chat2DBAIStreamClient {
        +streamCompletions(List~Message~, EventSourceListener)
    }
    class Chat2dbAIEventSourceListener {
        +onEvent(EventSource, String, String, String)
    }

    ChatController ..> AzureOpenAiStreamClient : invokes
    ChatController ..> Chat2DBAIStreamClient : invokes
    AzureOpenAiStreamClient --> AzureOpenAIEventSourceListener : uses
    Chat2DBAIStreamClient --> Chat2dbAIEventSourceListener : uses
```
Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/azure/client/AzureOpenAiStreamClient.java:32](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/client/Chat2DBAIStreamClient.java:42]()

## Strategy Selection: distributeAISql

The `distributeAISql` method acts as a router. It reads the current `AI_SQL_SOURCE` from the system configuration and dispatches the request to the corresponding client [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:374]().

### Logic Flow
1.  **Fetch Config**: Retrieves `AiSqlSourceEnum` (e.g., OPENAI, CHAT2DBAI, AZUREAI) [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:383]().
2.  **Initialize Listener**: Instantiates the appropriate `EventSourceListener` with the `SseEmitter`.
3.  **Client Execution**: Calls `streamCompletions()` on the provider-specific client [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:411]().

Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:374-450]()

## Embedding & Gateway Integration

For RAG (Retrieval-Augmented Generation) features, the backend includes `EmbeddingController` and `KnowledgeController`. These controllers use `distributeAIEmbedding` to generate vectors for table schemas or document sentences [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:73]().

### GatewayClientService
The `GatewayClientService` facilitates communication with the Chat2DB cloud gateway for centralized services:
*   **Vector Storage**: `schemaVectorSave` and `knowledgeVectorSave` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:121]().
*   **Vector Search**: `schemaVectorSearch` and `knowledgeVectorSearch` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:172]().

Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:25](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:51]()

---

# Page: RAG: Schema Embeddings & Knowledge Base

# RAG: Schema Embeddings & Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/TableVectorEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/TableVectorEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableVectorMappingDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableVectorMappingDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TableVectorMappingMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TableVectorMappingMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TableVectorMappingMapper.xml](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TableVectorMappingMapper.xml)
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



The Retrieval-Augmented Generation (RAG) subsystem in Chat2DB enhances AI accuracy by providing relevant database schema context and domain-specific knowledge during the prompt construction phase. It facilitates the conversion of natural language to SQL by indexing table structures (DDL) and document contents into vector databases (Milvus) or search engines (Elasticsearch).

## Architecture Overview

The RAG pipeline consists of two primary flows: **Ingestion** (Vectorizing schemas and documents) and **Retrieval** (Searching relevant context for prompts). The `EmbeddingController` and `KnowledgeController` manage these flows, while `GatewayClientService` acts as the bridge to the Chat2DB cloud gateway for persistent storage.

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how natural language queries are augmented with retrieved schema entities before being sent to the AI model.

**Title: RAG Prompt Augmentation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input (ChatQueryRequest)"]
        KnowledgeDoc["PDF/Text Documents"]
    end

    subgraph "Code Entity Space: Chat2DB Server"
        KC["KnowledgeController"]
        EC["EmbeddingController"]
        GCS["GatewayClientService"]
        TS["TableService"]
        DBC["ChatController.distributeAISql()"]
    end

    subgraph "Storage & Search Space"
        Milvus["Milvus (Vector DB)"]
        ES["Elasticsearch (Schema Index)"]
    end

    UserQuery -->|"search()"| KC
    KnowledgeDoc -->|"embeddings()"| KC
    KC -->|"distributeAIEmbedding()"| GCS
    GCS -->|"knowledgeVectorSave()"| Milvus

    TS -->|"pageQuery()"| EC
    EC -->|"queryTableDdl()"| GCS
    GCS -->|"schemaVectorSave()"| Milvus
    GCS -->|"schemaEsSave()"| ES

    UserQuery -->|"prompt()"| DBC
    DBC -->|"schemaVectorSearch()"| GCS
    GCS -->|"Retrieval"| Milvus
    GCS -->|"Retrieval"| ES
    Milvus -->|"Augmented Context"| DBC
    ES -->|"Augmented Context"| DBC
```
Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:87-154](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:60-86](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:102-130]()

---

## Schema Embedding Pipeline

The `EmbeddingController` is responsible for extracting DDL from data sources and synchronizing it with the vector store.

### Ingestion Process
1.  **Table Extraction**: The controller calls `TableService.pageQuery` to retrieve all tables for a given `dataSourceId` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:95-101]().
2.  **DDL Generation**: For each table, `queryTableDdl` is invoked to generate the `CREATE TABLE` statement [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:107-107]().
3.  **Vector Storage**:
    *   **Milvus**: Used for high-dimensional vector search via `schemaVectorSave` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:121-130]().
    *   **Elasticsearch**: Used for text-based schema search via `schemaEsSave` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:138-147]().
4.  **Persistence State**: The status is tracked in the `TABLE_VECTOR_MAPPING` table using `TableVectorMappingDO` [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableVectorMappingDO.java:20-55]().

### Key Methods
| Function | File | Description |
| :--- | :--- | :--- |
| `embeddings` | `EmbeddingController.java` | Main entry point for synchronizing datasource embeddings to Milvus [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:87-90](). |
| `es` | `EmbeddingController.java` | Synchronizes datasource schema content to Elasticsearch [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:165-166](). |
| `saveTableEmbedding` | `EmbeddingController.java` | Internal helper to push DDL strings to the Gateway [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:121-121](). |

Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/EmbeddingController.java:87-185](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TableVectorMappingDO.java:20-55]()

---

## Knowledge Base & Document Parsing

The `KnowledgeController` handles non-schema information, such as PDF documentation, to provide domain context (e.g., business logic rules).

### PDF Parsing Pipeline
The system uses an abstract parsing strategy to convert files into chunks for embedding.
1.  **Parsing**: `PdfParse` (extending `AbstractParser`) extracts text from `MultipartFile` input [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:64-65]().
2.  **Chunking**: The text is split into a `sentenceList` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:69-69]().
3.  **Vectorization**: Each chunk is sent to `distributeAIEmbedding` to obtain a vector representation (List of BigDecimals) [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:73-77]().
4.  **Gateway Ingestion**: The resulting vectors and sentences are saved via `gatewayClientService.knowledgeVectorSave` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:84-84]().

**Title: Document Vectorization Logic**
```mermaid
sequenceDiagram
    participant KC as KnowledgeController
    participant PP as PdfParse
    participant AI as AIClient (FastChat/OpenAI)
    participant GCS as GatewayClientService

    KC->>PP: parse(InputStream)
    PP-->>KC: List<String> sentences
    loop for each sentence
        KC->>AI: distributeAIEmbedding(sentence)
        AI-->>KC: FastChatEmbeddingResponse (Vector)
    end
    KC->>GCS: knowledgeVectorSave(KnowledgeRequest)
```
Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:60-86](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/DocParser/PdfParse.java:1-10]()

---

## Gateway Client Service

`GatewayClientService` is a centralized HTTP client (using the Forest framework) that interacts with the Chat2DB cloud infrastructure. It abstracts the complexities of Milvus and Elasticsearch interactions.

### Key API Endpoints
*   **Knowledge**:
    *   `knowledgeVectorSave`: POST `/api/client/milvus/knowledge/save` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:104-104]()
    *   `knowledgeVectorSearch`: POST `/api/client/milvus/knowledge/search` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:155-155]()
*   **Schema (Milvus)**:
    *   `schemaVectorSave`: POST `/api/client/milvus/schema/save` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:122-122]()
    *   `schemaVectorSearch`: POST `/api/client/milvus/schema/search` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:172-172]()
*   **Schema (Elasticsearch)**:
    *   `schemaEsSave`: POST `/api/client/es/schema/save` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:139-139]()
    *   `schemaEsSearch`: POST `/api/client/es/schema/search` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:189-189]()

Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java:97-198]()

---

## Prompt Augmentation (Retrieval)

When a user submits a query via `TextGenerationController` or `KnowledgeController.search`, the RAG system retrieves the most relevant context.

### Search and Augmentation logic
1.  **Vector Search**: The user's query is converted to a vector and searched in the knowledge base via `knowledgeVectorSearch` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:107-107]().
2.  **Prompt Reconstruction**:
    *   In `KnowledgeController`, the prompt is rewritten as: `"Based on [Retrieved Context]. Please answer [User Query]."` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:116-117]().
    *   In `TextGenerationController`, the system injects the database type and schema into a template [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java:51-63]().
3.  **Execution**: The augmented prompt is passed to `distributeAISql` to stream the response via SSE [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java:89-89]().

### Prompt Types
The `PromptType` enum defines the task context for the AI:
*   `NL_2_SQL`: Natural language to SQL conversion [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java:20-20]().
*   `TEXT_GENERATION`: General text generation using RAG context [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java:40-40]().

Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/TextGenerationController.java:45-90](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/KnowledgeController.java:95-132](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/enums/PromptType.java:15-53]()

---

# Page: AI Configuration (Frontend & Backend)

# AI Configuration (Frontend & Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/Setting/AiSetting/index.tsx](chat2db-client/src/blocks/Setting/AiSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/index.less](chat2db-client/src/blocks/Setting/index.less)
- [chat2db-client/src/blocks/Setting/index.tsx](chat2db-client/src/blocks/Setting/index.tsx)
- [chat2db-client/src/components/Popularize/index.less](chat2db-client/src/components/Popularize/index.less)
- [chat2db-client/src/components/Popularize/index.tsx](chat2db-client/src/components/Popularize/index.tsx)
- [chat2db-client/src/i18n/en-us/chat.ts](chat2db-client/src/i18n/en-us/chat.ts)
- [chat2db-client/src/i18n/zh-cn/chat.ts](chat2db-client/src/i18n/zh-cn/chat.ts)
- [chat2db-client/src/pages/main/dashboard/index.less](chat2db-client/src/pages/main/dashboard/index.less)
- [chat2db-client/src/pages/main/index.less](chat2db-client/src/pages/main/index.less)
- [chat2db-client/src/pages/main/index.tsx](chat2db-client/src/pages/main/index.tsx)
- [chat2db-client/src/service/ai.ts](chat2db-client/src/service/ai.ts)
- [chat2db-client/src/service/base.ts](chat2db-client/src/service/base.ts)
- [chat2db-client/src/service/outside.ts](chat2db-client/src/service/outside.ts)
- [chat2db-client/src/styles/global.less](chat2db-client/src/styles/global.less)
- [chat2db-client/src/theme/custom/light.less](chat2db-client/src/theme/custom/light.less)
- [chat2db-client/src/typings/ai.ts](chat2db-client/src/typings/ai.ts)
- [chat2db-client/src/typings/main.ts](chat2db-client/src/typings/main.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java)
- [chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml](chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-release.yml](chat2db-server/chat2db-server-start/src/main/resources/application-release.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-test.yml](chat2db-server/chat2db-server-start/src/main/resources/application-test.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application.yml](chat2db-server/chat2db-server-start/src/main/resources/application.yml)
- [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java](chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java)

</details>



Chat2DB provides a flexible AI integration layer supporting multiple providers including OpenAI, Azure, Chat2DBAI, and various Chinese LLMs. This page details the configuration flow from the frontend UI components to the backend REST controllers and persistence services.

## Overview of AI Configuration Flow

The configuration system allows users (with appropriate roles) to switch between AI sources and provide necessary credentials (API keys, hosts, models).

### Configuration Data Flow
Title: AI Configuration Request Flow
```mermaid
graph TD
    subgraph "Frontend (chat2db-client)"
        A["AiSetting Component"] -- "setAiSystemConfig()" --> B["settingStore"]
        B -- "POST /api/config/system_config/ai" --> C["ConfigController"]
    end

    subgraph "Backend (chat2db-server)"
        C --> D{"AiSqlSourceEnum"}
        D -- "CHAT2DBAI" --> E["saveChat2dbAIConfig()"]
        D -- "OPENAI" --> F["saveOpenAIConfig()"]
        E --> G["ConfigService.createOrUpdate()"]
        F --> G
        G --> H[("System Config Table")]
        E -- "refresh()" --> I["Chat2dbAIClient"]
        F -- "refresh()" --> J["OpenAIClient"]
    end
```
**Sources:** [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:55-67](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:64-108]()

## Frontend: AI Setting UI Block

The `AiSetting` block is the primary interface for managing AI providers. It is accessible via the `Setting` modal in the application footer [chat2db-client/src/pages/main/index.tsx:222-223]().

### Provider Selection and AIType Enum
The application supports a range of providers defined in the `AIType` enum:
*   `CHAT2DBAI`: The official Chat2DB proxy service.
*   `OPENAI`, `AZUREAI`, `RESTAI` (Custom), `ZHIPUAI`, `BAICHUANAI`, `WENXINAI`, `TONGYIQIANWENAI`.

**Sources:** [chat2db-client/src/typings/ai.ts:1-10](), [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:124-130]()

### Role-Based Access Control
AI configuration is restricted based on the user's role:
*   **Desktop Mode:** Always accessible.
*   **Server Mode:** Only users with `ADMIN` privileges can modify system-wide AI settings. Users with the `USER` role are presented with a "Permission Denied" warning [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:39-42]().

### Provider-Specific Form Configuration
Each AI type has a unique set of required fields (e.g., `apiKey`, `apiHost`, `model`, `secretKey`). These are mapped in `AIFormConfig` and dynamically rendered in the UI [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:88-104]().

**Sources:** [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:7-8](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:66-66]()

## Backend: Configuration Controllers

The backend handles AI settings through two main controllers: `ConfigController` for persistence and `AiConfigController` for dynamic gateway interactions.

### ConfigController
This controller manages the storage of provider credentials into the system configuration table.

*   **Endpoint:** `POST /api/config/system_config/ai`
*   **Request Object:** `AIConfigCreateRequest` (contains `aiSqlSource`, `apiKey`, `apiHost`, `model`, etc.) [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:64-65]().
*   **Implementation:** It uses a switch-case on `AiSqlSourceEnum` to delegate to specific save methods like `saveOpenAIConfig` or `saveChat2dbAIConfig` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:78-106]().
*   **Client Refresh:** After updating the database via `ConfigService`, the controller calls the static `refresh()` method on the corresponding AI client (e.g., `OpenAIClient.refresh()`) to reload settings into memory [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:146-146]().

### AiConfigController
Manages dynamic AI metadata and gateway-based authentication, specifically for the `CHAT2DBAI` provider.

*   **Login Status:** `getLoginStatus` polls the `GatewayClientService` to check if a user has authenticated via WeChat/Gateway and automatically saves the returned `apiKey` and `apiHost` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java:71-96]().
*   **Usage Tracking:** `remaininguses` fetches the remaining AI quota for the configured API key [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java:104-111]().

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java:40-50]()

## Gateway URL Resolution

A critical aspect of the `CHAT2DBAI` provider is the dynamic resolution of the gateway URL, which varies by environment and timezone.

Title: AI Gateway URL Prepending
```mermaid
graph LR
    subgraph "Frontend Resolution"
        A["localStorage: app-gateway-params"] --> B["window._appGatewayParams"]
        B -- "baseUrl" --> C["outsideUrlPrefix"]
        D["AIType.CHAT2DBAI"] -- "Prepends Gateway" --> E["apiHost: /model/"]
    end

    subgraph "Backend Resolution"
        F["Chat2dbProperties"] -- "gateway.modelBaseUrl" --> G["apiHost"]
    end
```

*   **Frontend Logic:** If the AI type is `CHAT2DBAI`, the client prepends the gateway base URL (defaulting to `http://test.sqlgpt.cn/gateway`) to the `/model/` path before sending the config to the backend [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:60-62]().
*   **Backend Logic:** When retrieving login status from the gateway, the backend constructs the `apiHost` using `chat2dbProperties.getGateway().getModelBaseUrl()` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java:88-92]().

**Sources:** [chat2db-client/src/service/base.ts:59-68](), [chat2db-client/src/blocks/Setting/AiSetting/index.tsx:60-62]()

## Key Classes and Entities

| Class/Entity | Layer | Description |
| :--- | :--- | :--- |
| `AiSqlSourceEnum` | Domain (API) | Enumeration of supported AI providers (OPENAI, CHAT2DBAI, etc.) [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java]() |
| `AIConfigCreateRequest` | Web API | DTO for receiving AI configuration from the frontend [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AIConfigCreateRequest.java]() |
| `ChatGptConfig` | Domain (API) | Internal model for ChatGPT-specific parameters like API key and host [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java]() |
| `GatewayClientService` | Web API (HTTP) | Service for communicating with the Chat2DB cloud gateway for auth and quota [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java]() |
| `ConfigService` | Domain (Core) | Service for persisting key-value pairs in the system configuration table [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:44-45]() |

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:44-51](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java:42-43]()

---

# Page: User, Team & Access Control

# User, Team & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/pages/main/team/datasource-management/index.less](chat2db-client/src/pages/main/team/datasource-management/index.less)
- [chat2db-client/src/pages/main/team/datasource-management/index.tsx](chat2db-client/src/pages/main/team/datasource-management/index.tsx)
- [chat2db-client/src/pages/main/team/index.less](chat2db-client/src/pages/main/team/index.less)
- [chat2db-client/src/pages/main/team/index.tsx](chat2db-client/src/pages/main/team/index.tsx)
- [chat2db-client/src/pages/main/team/team-management/index.less](chat2db-client/src/pages/main/team/team-management/index.less)
- [chat2db-client/src/pages/main/team/team-management/index.tsx](chat2db-client/src/pages/main/team/team-management/index.tsx)
- [chat2db-client/src/pages/main/team/universal-add-modal/index.less](chat2db-client/src/pages/main/team/universal-add-modal/index.less)
- [chat2db-client/src/pages/main/team/universal-add-modal/index.tsx](chat2db-client/src/pages/main/team/universal-add-modal/index.tsx)
- [chat2db-client/src/pages/main/team/universal-drawer/index.less](chat2db-client/src/pages/main/team/universal-drawer/index.less)
- [chat2db-client/src/pages/main/team/universal-drawer/index.tsx](chat2db-client/src/pages/main/team/universal-drawer/index.tsx)
- [chat2db-client/src/pages/main/team/user-management/index.less](chat2db-client/src/pages/main/team/user-management/index.less)
- [chat2db-client/src/pages/main/team/user-management/index.tsx](chat2db-client/src/pages/main/team/user-management/index.tsx)
- [chat2db-client/src/service/team.ts](chat2db-client/src/service/team.ts)
- [chat2db-client/src/typings/team.ts](chat2db-client/src/typings/team.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java)

</details>



Chat2DB provides a comprehensive multi-user management system designed for collaborative environments. It allows administrators to manage users, organize them into teams, and control granular access to database resources (Data Sources). This system ensures that sensitive connection credentials and database operations are restricted to authorized personnel.

## Overview of Access Control

The access control model in Chat2DB is built around three primary entities: **Users**, **Teams**, and **Data Sources**. Permissions can be granted directly to a user or inherited via team membership.

### System Interaction Model

The following diagram illustrates how the frontend management components interact with the backend Admin API and Domain services to manage these relationships.

**Management Flow: UI to Code Entities**
```mermaid
graph TD
    subgraph "Frontend (chat2db-client)"
        UI["Team Management Page"] -- "calls" --> TS["team.ts (Service)"]
        UI --- UD["UniversalDrawer"]
        UI --- UAM["UniversalAddModal"]
    end

    subgraph "Backend Admin API (web-admin-api)"
        TS -- "HTTP GET/POST" --> UAC["UserAdminController"]
        TS -- "HTTP GET/POST" --> TAC["TeamAdminController"]
        TS -- "HTTP GET/POST" --> DSAC["DataSourceAdminController"]
        
        UAC -- "uses" --> UTAC["UserTeamAdminController"]
        UAC -- "uses" --> UDSAC["UserDataSourceAdminController"]
    end

    subgraph "Domain Layer (domain-core)"
        UTAC -- "invokes" --> TUS["TeamUserServiceImpl"]
        UDSAC -- "invokes" --> DAS["DataSourceAccessServiceImpl"]
        DSAC -- "invokes" --> DSS["DataSourceServiceImpl"]
    end

    subgraph "Persistence"
        TUS -- "MyBatis" --> TUM["TeamUserMapper"]
        DAS -- "MyBatis" --> DAM["DataSourceAccessMapper"]
    end
```
**Sources:** [chat2db-client/src/pages/main/team/index.tsx:10-31](), [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java:31-51](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:68-110]()

---

## Authentication & Login

Chat2DB supports standard user authentication and OAuth flows. Upon successful login, a token is generated and persisted in the frontend's `localStorage`. This token is automatically injected into the `Header` of every subsequent API request by the service layer.

The backend uses a `WebMvcConfigurer` interceptor chain to validate the `LoginUser` context before allowing access to protected resources.

For details, see [Authentication & Login](#7.1).

**Sources:** [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ContextUtils.java:1-20](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:97-104]()

---

## Team Management & Data Source Access

The team management module allows administrators to create logical groupings of users and assign data source permissions at scale.

### Key Management Components
*   **User Management**: CRUD operations on user accounts, including setting roles (e.g., `ADMIN`, `USER`) and status (`VALID`, `INVALID`) [chat2db-client/src/pages/main/team/user-management/index.tsx:36-108]().
*   **Team Management**: Creating teams and managing their membership. Users can be batch-added to teams via the `UserTeamAdminController` [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java:60-77]().
*   **Data Source Access**: Granting "Shared" data source access to specific users or teams. The `DataSourceAccessService` manages the `DataSourceAccessDO` entities that link resources to subjects [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java:68-86]().

### Data Source Permission Logic
When a data source is created, its `kind` (Private or Shared) determines its visibility. `SHARED` data sources can only be created by administrators [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:92-100]().

**Entity Relationship Diagram**
```mermaid
erDiagram
    "USER (UserDO)" ||--o{ "TEAM_USER (TeamUserDO)" : belongs_to
    "TEAM (TeamDO)" ||--o{ "TEAM_USER (TeamUserDO)" : contains
    "DATA_SOURCE (DataSourceDO)" ||--o{ "DATA_SOURCE_ACCESS (DataSourceAccessDO)" : has_permissions
    "USER (UserDO)" ||--o{ "DATA_SOURCE_ACCESS (DataSourceAccessDO)" : assigned_to
    "TEAM (TeamDO)" ||--o{ "DATA_SOURCE_ACCESS (DataSourceAccessDO)" : assigned_to
```
**Sources:** [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:154-160](), [chat2db-client/src/typings/team.ts:1-50](), [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java:68-86]()

### UI Implementation
The frontend provides a unified interface for these relations:
*   **`UniversalDrawer`**: A side panel used to view and delete affiliations (e.g., users in a team, or data sources accessible to a user) [chat2db-client/src/pages/main/team/universal-drawer/index.tsx:77-166]().
*   **`UniversalAddModal`**: A searchable modal using `debounce` to fetch and batch-assign users, teams, or data sources [chat2db-client/src/pages/main/team/universal-add-modal/index.tsx:28-61]().

For details, see [Team Management & Data Source Access](#7.2).

**Sources:** [chat2db-client/src/pages/main/team/index.tsx:12-31](), [chat2db-client/src/pages/main/team/datasource-management/index.tsx:34-87](), [chat2db-client/src/pages/main/team/user-management/index.tsx:197-221]()

---

# Page: Authentication & Login

# Authentication & Login

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/Setting/ProxySetting/index.tsx](chat2db-client/src/blocks/Setting/ProxySetting/index.tsx)
- [chat2db-client/src/i18n/en-us/login.ts](chat2db-client/src/i18n/en-us/login.ts)
- [chat2db-client/src/i18n/zh-cn/login.ts](chat2db-client/src/i18n/zh-cn/login.ts)
- [chat2db-client/src/pages/login/index.less](chat2db-client/src/pages/login/index.less)
- [chat2db-client/src/pages/login/index.tsx](chat2db-client/src/pages/login/index.tsx)
- [chat2db-client/src/service/user.ts](chat2db-client/src/service/user.ts)
- [chat2db-client/src/store/user/index.ts](chat2db-client/src/store/user/index.ts)
- [chat2db-client/src/typings/user.ts](chat2db-client/src/typings/user.ts)
- [chat2db-client/src/utils/eventSource.ts](chat2db-client/src/utils/eventSource.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/user/TeamUserPageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/user/TeamUserPageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamUserService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/TeamUserService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/UserService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/UserService.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/thymeleaf/ThymeleafController.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/thymeleaf/ThymeleafController.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/param/PageQueryParam.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/param/PageQueryParam.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/request/PageQueryRequest.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/wrapper/request/PageQueryRequest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/LoginUser.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/LoginUser.java)
- [chat2db-server/chat2db-server-web-start/src/main/java/ai/chat2db/server/web/start/controller/thymeleaf/ThymeleafController.java](chat2db-server/chat2db-server-web-start/src/main/java/ai/chat2db/server/web/start/controller/thymeleaf/ThymeleafController.java)

</details>



Chat2DB provides a robust authentication system designed for both standalone desktop use and multi-user team environments. The system manages the transition between unauthenticated and authenticated states via a React-based login interface, a Spring Boot security interceptor chain, and token-based session persistence.

## Authentication Overview

The authentication flow starts at the `Login` page and involves the `OauthController` for credential verification. Once authenticated, a token is issued and persisted in the browser's `localStorage` and cookies, which is then injected into subsequent API requests via the frontend service layer.

### Authentication Data Flow
The following diagram illustrates the transition from the login UI to the backend security context.

**Diagram: Authentication Flow**
```mermaid
sequenceDiagram
    participant UI as "Login Component [index.tsx]"
    participant Service as "User Service [user.ts]"
    participant Oauth as "OauthController [OauthController.java]"
    participant Store as "User Store [store/user/index.ts]"
    participant Context as "ContextUtils [ContextUtils.java]"

    UI->>Service: "userLogin(formData)"
    Service->>Oauth: "POST /api/oauth/login_a"
    Oauth-->>Service: "ActionResult (token)"
    Service-->>UI: "token"
    UI->>Store: "queryCurUser()"
    Store->>Oauth: "GET /api/oauth/user_a"
    Oauth->>Context: "queryLoginUser()"
    Context-->>Oauth: "LoginUser Object"
    Oauth-->>Store: "IUserVO"
    Store->>Store: "document.cookie = CHAT2DB.USER_ID"
    UI->>UI: "navigate('/')"
```
Sources: [chat2db-client/src/pages/login/index.tsx:23-29](), [chat2db-client/src/service/user.ts:6-8](), [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java:47-51](), [chat2db-client/src/store/user/index.ts:37-45]()

## Frontend Implementation

### Login Page
The login interface is implemented in `chat2db-client/src/pages/login/index.tsx`. It uses Ant Design components for the form and handles initial cleanup of local storage upon mounting to ensure a clean session [chat2db-client/src/pages/login/index.tsx:19-21]().

*   **Default Credentials**: The system defaults to `chat2db` for both username and password [chat2db-client/src/i18n/zh-cn/login.ts:12]().
*   **Token Persistence**: Upon successful login, the `queryCurUser` function updates the `useUserStore` and sets a `CHAT2DB.USER_ID` cookie [chat2db-client/src/store/user/index.ts:41-43]().

### Token Lifecycle & Header Injection
For standard REST requests, the `createRequest` factory handles token management. For real-time updates via Server-Sent Events (SSE), the `connectToEventSource` utility manually retrieves the `DBHUB` token from `localStorage` and injects it into the `EventSourcePolyfill` headers [chat2db-client/src/utils/eventSource.ts:16-23]().

Sources: [chat2db-client/src/pages/login/index.tsx:1-86](), [chat2db-client/src/utils/eventSource.ts:1-45](), [chat2db-client/src/store/user/index.ts:1-46]()

## Backend Architecture

### OauthController
The `OauthController` serves as the entry point for authentication requests. It provides endpoints for logging in, logging out, and retrieving the current user's profile.

*   **Login**: `/api/oauth/login_a` [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java:47-51]().
*   **User Info**: `/api/oauth/user_a` returns the `LoginUser` details stored in the current security context [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java:85-88]().

### Interceptor Chain (Chat2dbWebMvcConfigurer)
The `Chat2dbWebMvcConfigurer` defines the security interceptor logic. In Desktop mode, it automatically populates the `LoginUser` context with a default user ID [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java:71-72]().

**Key Functions:**
*   `preHandle`: Sets up the `Dbutils` session and attempts to retrieve the `LoginUser` from `MemoryCacheManage` [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java:68-86]().
*   `afterCompletion`: Ensures the `ContextUtils` and `Dbutils` sessions are cleared after the request finishes to prevent memory leaks [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java:101-106]().

### ThymeleafController
To support Single Page Application (SPA) routing, the `ThymeleafController` maps common frontend routes (like `/login`, `/workspace`, `/dashboard`) to the initial `index` template, allowing the frontend router to take over [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/thymeleaf/ThymeleafController.java:25-28]().

Sources: [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbWebMvcConfigurer.java:46-116](), [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/oauth/OauthController.java:33-94](), [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/controller/thymeleaf/ThymeleafController.java:15-35]()

## Models & Schemas

### LoginUser Model
The `LoginUser` class is the primary data structure used to track authenticated users across the backend [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/LoginUser.java:22-50]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `Long` | Unique user identifier |
| `nickName` | `String` | Display name of the user |
| `admin` | `Boolean` | Flag indicating administrative privileges |
| `roleCode` | `String` | Role identifier (e.g., ADMIN, USER, DESKTOP) |
| `token` | `String` | The authentication token string |

### IUserVO (Frontend)
The frontend uses the `IUserVO` type to represent the user state in the store [chat2db-client/src/typings/user.ts:16-22]().

**Diagram: Authentication Code Entities**
```mermaid
classDiagram
    class LoginUser {
        +Long id
        +String nickName
        +Boolean admin
        +String roleCode
        +String token
    }
    class IUserVO {
        +number id
        +string nickName
        +boolean admin
        +string roleCode
        +string token
    }
    class RoleCodeEnum {
        <<enumeration>>
        ADMIN
        USER
        DESKTOP
    }
    LoginUser --> RoleCodeEnum : uses
    IUserVO ..> LoginUser : maps to
```
Sources: [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/LoginUser.java:22-50](), [chat2db-client/src/typings/user.ts:1-22]()

---

# Page: Team Management & Data Source Access

# Team Management & Data Source Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/i18n/en-us/team.ts](chat2db-client/src/i18n/en-us/team.ts)
- [chat2db-client/src/i18n/zh-cn/team.ts](chat2db-client/src/i18n/zh-cn/team.ts)
- [chat2db-client/src/pages/main/team/datasource-management/index.less](chat2db-client/src/pages/main/team/datasource-management/index.less)
- [chat2db-client/src/pages/main/team/datasource-management/index.tsx](chat2db-client/src/pages/main/team/datasource-management/index.tsx)
- [chat2db-client/src/pages/main/team/index.less](chat2db-client/src/pages/main/team/index.less)
- [chat2db-client/src/pages/main/team/index.tsx](chat2db-client/src/pages/main/team/index.tsx)
- [chat2db-client/src/pages/main/team/team-management/index.less](chat2db-client/src/pages/main/team/team-management/index.less)
- [chat2db-client/src/pages/main/team/team-management/index.tsx](chat2db-client/src/pages/main/team/team-management/index.tsx)
- [chat2db-client/src/pages/main/team/universal-add-modal/index.less](chat2db-client/src/pages/main/team/universal-add-modal/index.less)
- [chat2db-client/src/pages/main/team/universal-add-modal/index.tsx](chat2db-client/src/pages/main/team/universal-add-modal/index.tsx)
- [chat2db-client/src/pages/main/team/universal-drawer/index.less](chat2db-client/src/pages/main/team/universal-drawer/index.less)
- [chat2db-client/src/pages/main/team/universal-drawer/index.tsx](chat2db-client/src/pages/main/team/universal-drawer/index.tsx)
- [chat2db-client/src/pages/main/team/user-management/index.less](chat2db-client/src/pages/main/team/user-management/index.less)
- [chat2db-client/src/pages/main/team/user-management/index.tsx](chat2db-client/src/pages/main/team/user-management/index.tsx)
- [chat2db-client/src/service/team.ts](chat2db-client/src/service/team.ts)
- [chat2db-client/src/typings/team.ts](chat2db-client/src/typings/team.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Dashboard.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Dashboard.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Team.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Team.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/User.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/User.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/user/TeamUserComprehensivePageQueryParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/team/user/TeamUserComprehensivePageQueryParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/user/UserSelector.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/user/UserSelector.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DataSourceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/DataSourceConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/UserConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/UserConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamUserServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamUserServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/UserServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/UserServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DashboardDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DashboardDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DbhubUserDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DbhubUserDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TeamDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TeamDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DashboardMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DashboardMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DbhubUserMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/DbhubUserMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TeamUserCustomMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/TeamUserCustomMapper.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TeamUserCustomMapper.xml](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/resources/mapper/TeamUserCustomMapper.xml)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages.properties)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAccessAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/DataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamUserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/converter/TeamUserAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/request/TeamCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/request/TeamCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserDataSourceAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserDataSourcesAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/converter/UserTeamAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/request/UserCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/request/UserCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/request/UserUpdateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/request/UserUpdateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/vo/UserPageQueryVO.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/vo/UserPageQueryVO.java)

</details>



The Team Management subsystem provides the administrative interface and backend logic for managing users, teams, and their respective access rights to shared data sources. It implements a Role-Based Access Control (RBAC) model where data source permissions can be granted directly to users or inherited through team memberships.

## Frontend Architecture

The team management UI is organized into three primary modules within the `Team` component, which uses an Ant Design `Tabs` layout to navigate between management contexts [chat2db-client/src/pages/main/team/index.tsx:10-54]().

### UI Component Structure

| Component | Responsibility | Source File |
| :--- | :--- | :--- |
| `Team` | Main entry point and tab container for management modules. | [chat2db-client/src/pages/main/team/index.tsx:10-54]() |
| `UserManagement` | CRUD for user accounts and triggers for user-team/user-datasource affiliation. | [chat2db-client/src/pages/main/team/user-management/index.tsx:18-243]() |
| `TeamManagement` | CRUD for teams and triggers for team-user/team-datasource affiliation. | [chat2db-client/src/pages/main/team/team-management/index.tsx:18-232]() |
| `DataSourceManagement` | Management of shared data sources and their access permissions. | [chat2db-client/src/pages/main/team/datasource-management/index.tsx:15-207]() |
| `UniversalDrawer` | A shared drawer component for managing many-to-many relationships (e.g., adding users to teams). | [chat2db-client/src/pages/main/team/universal-drawer/index.tsx:59-335]() |

### Data Flow: Frontend to Admin API
The following diagram illustrates how the frontend components interact with the backend Admin controllers through the service layer.

**Team Management Request Flow**
```mermaid
graph TD
    subgraph "Frontend Space (React)"
        A["TeamManagement.tsx"] -- "calls" --> B["service/team.ts"]
        C["UserManagement.tsx"] -- "calls" --> B
        D["UniversalDrawer.tsx"] -- "calls" --> B
    end

    subgraph "Backend Admin API (Web Layer)"
        B -- "GET /api/admin/team/page" --> E["TeamAdminController"]
        B -- "POST /api/admin/user/team/batch_create" --> F["UserTeamAdminController"]
        B -- "DELETE /api/admin/user/{id}" --> G["UserAdminController"]
    end

    subgraph "Domain Layer"
        E -- "invokes" --> H["TeamService"]
        F -- "invokes" --> I["TeamUserService"]
        G -- "invokes" --> J["UserService"]
    end
```
**Sources:** [chat2db-client/src/service/team.ts:1-120](), [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/TeamAdminController.java:29-100](), [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java:31-89]()

## Backend Domain Implementation

The backend logic is partitioned into services handling specific entities and their relationships. Access control is enforced at the service level, particularly for shared data sources.

### Team and User Services
*   **TeamUserServiceImpl**: Manages the link between users and teams. It supports comprehensive pagination queries that can filter by both user search keys and team search keys [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamUserServiceImpl.java:76-88]().
*   **DataSourceServiceImpl**: Handles the lifecycle of data sources. It includes logic to check permissions before creation or update. Specifically, creating a `SHARED` data source requires the user to have administrator privileges [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:92-99]().

### Permission and Access Control
Permissions are verified using `PermissionUtils.checkOperationPermission`, which ensures the current user has the right to modify a specific resource [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:137-150]().

**Entity Relationship and Persistence**
```mermaid
classDiagram
    class "DataSourceDO" {
        Long id
        String alias
        String kind
        Long userId
    }
    class "TeamDO" {
        Long id
        String code
        String name
    }
    class "DbhubUserDO" {
        Long id
        String userName
        String roleCode
    }
    class "DataSourceAccessDO" {
        Long id
        Long dataSourceId
        String accessObjectType
        Long accessObjectId
    }
    class "TeamUserDO" {
        Long id
        Long teamId
        Long userId
    }

    DataSourceDO "1" -- "*" DataSourceAccessDO : "has access rules"
    DbhubUserDO "1" -- "*" TeamUserDO : "belongs to"
    TeamDO "1" -- "*" TeamUserDO : "contains"
    DataSourceAccessDO ..> DbhubUserDO : "can target (USER)"
    DataSourceAccessDO ..> TeamDO : "can target (TEAM)"
```
**Sources:** [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DataSourceDO.java:1-50](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DataSourceAccessDO.java:1-40](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/TeamUserDO.java:1-35]()

## Data Source Access Management

Access to data sources is managed through `DataSourceAccessService` (and its admin controller `DataSourceAccessAdminController`). Permissions can be granted to an "Access Object", which is either a `USER` or a `TEAM`.

### Key Functions
*   **Batch Creation**: `UserTeamAdminController.batchCreate` allows adding a user to multiple teams simultaneously by iterating through `teamIdList` and invoking `teamUserService.create` [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/user/UserTeamAdminController.java:60-77]().
*   **Data Source Pre-warming**: When a data source is created, `DataSourceServiceImpl.preWarmingData` attempts an initial connection to cache database/schema metadata immediately [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DataSourceServiceImpl.java:112-132]().

## Internationalization (i18n)

The team features rely on a centralized i18n system for labels and error messages.

*   **Frontend**: Keys like `team.tab.datasource` and `team.action.addTeam` are defined in locale files (e.g., `zh-cn/team.ts`) and accessed via the `i18n()` helper [chat2db-client/src/pages/main/team/index.tsx:15-27]().
*   **Backend**: System-level messages (e.g., `common.permissionDenied`, `user.canNotOperateSystemAccount`) are managed in `messages.properties` files [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages.properties:10-30]().
*   **Utility**: The `I18nUtils` class provides static methods to retrieve localized strings based on the current `LocaleContextHolder` [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java:29-41]().

**Sources:** [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties:1-47](), [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties:1-46](), [chat2db-client/src/pages/main/team/index.tsx:7-31]()

---

# Page: Dashboard & Data Export

# Dashboard & Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/i18n/en-us/dashboard.ts](chat2db-client/src/i18n/en-us/dashboard.ts)
- [chat2db-client/src/i18n/zh-cn/dashboard.ts](chat2db-client/src/i18n/zh-cn/dashboard.ts)
- [chat2db-client/src/pages/main/dashboard/chart-item/index.less](chat2db-client/src/pages/main/dashboard/chart-item/index.less)
- [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx](chat2db-client/src/pages/main/dashboard/chart-item/index.tsx)
- [chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx](chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx)
- [chat2db-client/src/pages/main/dashboard/index.tsx](chat2db-client/src/pages/main/dashboard/index.tsx)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Chart.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Chart.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/ChartMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/ChartMapper.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/vo/ChartVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/vo/ChartVO.java)

</details>



The **Dashboard and Data Export** systems in Chat2DB provide users with the ability to visualize query results through interactive charts and share database information via various export formats. The Dashboard system leverages **ECharts** for frontend visualization, while the export system handles both raw data extraction (DML) and schema documentation (DDL).

## Dashboard & Charts

The Dashboard feature allows users to organize multiple SQL-driven visualizations into a single view. Each visualization is encapsulated in a `ChartItem`, which maps a specific SQL query to a graphical representation like a Pie, Bar, or Line chart.

### Core Components
- **Dashboard Management**: The `DashboardController` handles the lifecycle of dashboard containers, including creation, deletion, and layout persistence [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java:1-50]().
- **Chart Items**: Individual charts are managed via `ChartController` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java:35-37](). The frontend `ChartItem` component uses `ConsoleEditor` to define the SQL `ddl` and `sqlService.executeSql` to fetch data [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:12-14]().
- **Visualization**: Data is transformed from SQL result sets into ECharts-compatible formats using `handleSQLResult2ChartData` [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:20-30](). Supported types include `PieChart` [chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx:11-54](), Bar, and Line.

### Dashboard Architecture

The following diagram illustrates the flow from a SQL query defined in the UI to a rendered chart persisted in the database.

**Chart Creation and Rendering Flow**
```mermaid
graph TD
    subgraph "Frontend (React)"
        A["Dashboard Page"] -- "contains" --> B["ChartItem Component"]
        B -- "SQL Editor" --> C["ConsoleEditor"]
        B -- "Execute SQL" --> D["sqlService.executeSql"]
        B -- "Render" --> E["ReactEcharts (Pie/Bar/Line)"]
    end

    subgraph "Backend (Spring Boot)"
        F["ChartController"] -- "CRUD" --> G["ChartService"]
        G -- "Persist" --> H["ChartMapper (MyBatis)"]
        H -- "Store" --> I[("H2/CHART Table")]
    end

    D -- "REST API" --> J["RdbDmlController"]
    C -- "Update Config" --> F
```
**Sources:** [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:121-151](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java:81-85](), [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java:19-22]()

For details on chart types and the ECharts integration, see [Dashboard & Charts](#8.1).

---

## Data Export

Chat2DB supports exporting data at two levels: query results (DML) and database structures (DDL/Documentation).

### Export Capabilities
- **Query Results**: Users can export the output of any SQL execution. This is primarily handled by the `RdbDmlExportController`.
- **Database Documentation**: The `DatabaseExportService` generates comprehensive schema documentation. Supported formats typically include Excel, Markdown, HTML, and Word.
- **Configuration Import**: The `ConverterController` allows users to transition from other tools by importing connection configurations from Navicat or DBeaver.

### Export Entity Mapping

The system uses specific enums and models to manage export parameters.

| Entity / Enum | Role | Code Reference |
| :--- | :--- | :--- |
| `ChartDO` | Persistence model for chart metadata and SQL | [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java:22]() |
| `ChartCreateRequest` | API request body for new charts | [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java:11]() |
| `onExport2Image` | Frontend function to export charts as PNG | [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:196-218]() |

**Data Export Flow**
```mermaid
graph LR
    subgraph "User Action"
        U["Export Request"]
    end

    subgraph "Backend Services"
        CTRL["RdbDmlExportController / RdbDocController"]
        SRV["DatabaseExportService"]
        EXP["ExportTypeEnum (Excel/MD/HTML)"]
    end

    subgraph "Output"
        FILE["Generated Document / CSV"]
    end

    U --> CTRL
    CTRL --> SRV
    SRV --> EXP
    SRV --> FILE
```

For details on the export implementation and supported file formats, see [Data Export](#8.2).

---

## Child Pages
- [Dashboard & Charts](#8.1) — Deep dive into `ChartController`, `DashboardService`, and the `ECharts` frontend implementation.
- [Data Export](#8.2) — Technical details of `RdbDmlExportController`, `DatabaseExportService`, and cross-tool configuration converters.

---

# Page: Dashboard & Charts

# Dashboard & Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/i18n/en-us/dashboard.ts](chat2db-client/src/i18n/en-us/dashboard.ts)
- [chat2db-client/src/i18n/zh-cn/dashboard.ts](chat2db-client/src/i18n/zh-cn/dashboard.ts)
- [chat2db-client/src/pages/main/dashboard/chart-item/index.less](chat2db-client/src/pages/main/dashboard/chart-item/index.less)
- [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx](chat2db-client/src/pages/main/dashboard/chart-item/index.tsx)
- [chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx](chat2db-client/src/pages/main/dashboard/chart/pie/index.tsx)
- [chat2db-client/src/pages/main/dashboard/index.tsx](chat2db-client/src/pages/main/dashboard/index.tsx)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCharsetEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCharsetEnum.java)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCollationEnum.java](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/type/MysqlCollationEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Chart.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Chart.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardSelector.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardSelector.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DashboardService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/DashboardService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/Dbutils.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/ChartMapper.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/mapper/ChartMapper.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/Application.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/AsyncContextRefreshedListener.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/AsyncContextRefreshedListener.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/ConfigJson.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/model/ConfigJson.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/ConfigUtils.java)
- [chat2db-server/chat2db-server-web-start/src/main/resources/application.yml](chat2db-server/chat2db-server-web-start/src/main/resources/application.yml)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/request/ChartCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/vo/ChartVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/vo/ChartVO.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDocController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDocController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/event/TemplateEvent.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/event/TemplateEvent.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DmlRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DmlRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/SystemVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/system/vo/SystemVO.java)

</details>



The Dashboard and Charts subsystem in Chat2DB provides a visual interface for data analysis, allowing users to execute SQL queries and transform the resulting data sets into interactive visualizations. It utilizes a grid-based layout for dashboards and integrates ECharts for rendering various chart types.

## 1. Subsystem Architecture

The architecture follows a standard client-server pattern where the frontend manages layout and chart rendering, while the backend handles the persistence of chart configurations and dashboard metadata.

### Data Flow Diagram: SQL to Chart Visualization

This diagram illustrates how a Natural Language or SQL query becomes a visual chart entity.

```mermaid
graph TD
    subgraph "Natural Language / SQL Space"
        User["User Input (SQL/NL)"]
        ConsoleEditor["ConsoleEditor [chat2db-client]"]
    end

    subgraph "Frontend Code Entities"
        ChartItem["ChartItem Component"]
        SQLService["sqlService.executeSql"]
        DataTransform["handleSQLResult2ChartData"]
    end

    subgraph "Backend Code Entities"
        ChartController["ChartController (REST)"]
        ChartService["ChartServiceImpl (Domain)"]
        ChartDO["ChartDO (Repository Entity)"]
        SQLExecutor["SQLExecutor (SPI)"]
    end

    User --> ConsoleEditor
    ConsoleEditor --> ChartItem
    ChartItem --> SQLService
    SQLService -- "POST /api/rdb/dml/execute" --> SQLExecutor
    SQLExecutor -- "Raw ResultSet" --> SQLService
    SQLService --> DataTransform
    DataTransform -- "IChartItem.sqlData" --> ChartItem
    ChartItem -- "ECharts Option" --> LinePieBar["Line/Pie/Bar Components"]
    
    ChartItem -- "POST /api/chart/update" --> ChartController
    ChartController --> ChartService
    ChartService --> ChartDO
```

**Sources:**
*   [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:121-151]() (SQL Execution flow)
*   [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:20-30]() (Data transformation logic)
*   [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java:1-50]() (Backend entry point)

---

## 2. Frontend Implementation

### Dashboard Layout (`Dashboard` Component)
The main dashboard page manages a list of dashboards and their layouts. It uses a 2D array representation (`number[][]`) stored in the `schema` field to define rows and columns of charts.

*   **Layout Persistence:** The layout is stored as a JSON string in `DashboardDO.schema`, representing the grid of `chartId` values [chat2db-client/src/pages/main/dashboard/index.tsx:148-175]().
*   **Dynamic Modification:** Users can add charts to the top, bottom, left, or right of existing items, which triggers an update to the `schema` array [chat2db-client/src/pages/main/dashboard/index.tsx:145-175]().

### Chart Item (`ChartItem` Component)
The `ChartItem` is the atomic unit of the dashboard. It encapsulates:
1.  **SQL Editor:** A `ConsoleEditor` for writing the query that powers the chart [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:12]().
2.  **Execution Logic:** The `handleExecuteSQL` function sends the SQL to the backend and processes the `headerList` and `dataList` into a format suitable for charts [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:121-151]().
3.  **Configuration:** A form to select the `chartType` (Line, Bar, Pie), and map SQL columns to `xAxis` and `yAxis` [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:168-170]().

### Visualization Components
Chat2DB integrates ECharts through specialized wrapper components:
*   **Line/Bar:** Map data series to Cartesian coordinates.
*   **Pie:** Uses `countArrayElements` to aggregate frequency data if a single column is selected [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:32-48]().

**Sources:**
*   [chat2db-client/src/pages/main/dashboard/index.tsx:197-235]() (Grid rendering logic)
*   [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:6-8]() (Chart component imports)

---

## 3. Backend Implementation

### Domain Models & Persistence
The backend stores dashboard and chart configurations in an H2 database (default) using MyBatis Plus.

| Entity | Purpose | Key Fields |
| :--- | :--- | :--- |
| `DashboardDO` | Metadata for a dashboard collection. | `name`, `description`, `schema` (layout JSON) |
| `ChartDO` | Individual chart configuration. | `ddl` (SQL), `schema` (axis/type config), `dataSourceId` |
| `DashboardChartRelationDO` | Many-to-many mapping between dashboards and charts. | `dashboardId`, `chartId` |

**Sources:**
*   [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DashboardDO.java:1-20]()
*   [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/ChartDO.java:1-30]()
*   [chat2db-server/chat2db-server-domain/chat2db-server-domain-repository/src/main/java/ai/chat2db/server/domain/repository/entity/DashboardChartRelationDO.java:1-15]()

### Service Layer (`DashboardServiceImpl`)
The service layer handles complex operations like updating dashboard layouts and managing relations.

*   **`find(Long id)`**: Retrieves dashboard details and joins with `DashboardChartRelationMapper` to populate the list of `chartIds` [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java:84-96]().
*   **`updateWithPermission`**: Validates user ownership via `PermissionUtils` before modifying dashboard metadata or relations [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java:68-81]().

```mermaid
sequenceDiagram
    participant C as ChartController
    participant S as DashboardServiceImpl
    participant M as DashboardMapper
    participant R as DashboardChartRelationMapper

    C->>S: updateWithPermission(param)
    S->>S: checkOperationPermission(userId)
    S->>M: updateById(dashboardDO)
    Note over S,R: If chartIds present
    S->>R: deleteDashboardRelation(dashboardId)
    S->>R: insertDashboardRelation(dashboardId, chartIds)
    S-->>C: ActionResult.isSuccess()
```

**Sources:**
*   [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/DashboardServiceImpl.java:40-163]()

---

## 4. REST Endpoints

### DashboardController
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/dashboard/list` | Returns all dashboards for the current user. |
| `GET` | `/api/dashboard/{id}` | Returns a specific dashboard and its chart IDs. |
| `POST` | `/api/dashboard/create` | Creates a new dashboard. |
| `POST` | `/api/dashboard/update` | Updates metadata and layout schema. |

### ChartController
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/chart/{id}` | Returns chart SQL and configuration. |
| `POST` | `/api/chart/create` | Initializes a new chart entity. |
| `POST` | `/api/chart/update` | Saves SQL (DDL) and ECharts configuration. |

**Sources:**
*   [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/DashboardController.java:1-60]()
*   [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/dashboard/ChartController.java:1-60]()

---

## 5. Key Functions & Utilities

### Data Transformation (`handleSQLResult2ChartData`)
Located in `chart-item/index.tsx`, this function converts the backend's standard SQL execution result into a keyed object where each key is a column name, and the value contains an array of data points [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:20-30]().

### Image Export (`onExport2Image`)
Utilizes the ECharts `getDataURL` method to generate a PNG representation of the chart. It creates a temporary canvas to handle device pixel ratio adjustments and triggers a browser download [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:196-218]().

**Sources:**
*   [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:20-30]()
*   [chat2db-client/src/pages/main/dashboard/chart-item/index.tsx:196-218]()

---

# Page: Data Export

# Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportFileSuffix.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportFileSuffix.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportSizeEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportSizeEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportTypeEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportTypeEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DatabaseExportDataParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DatabaseExportDataParam.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ParamBusinessException.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/exception/ParamBusinessException.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/CommonCipher.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/CommonCipher.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat11Cipher.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat11Cipher.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat12Cipher.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/cipher/Navicat12Cipher.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DBSValueEncryptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DBSValueEncryptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DefaultValueEncryptor.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/dbeaver/DefaultValueEncryptor.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/DataBaseType.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/DataBaseType.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/ExportConstants.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/ExportConstants.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/VersionEnum.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/enums/VersionEnum.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/factory/CipherFactory.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/factory/CipherFactory.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/ConverterService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/ConverterService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/vo/UploadVO.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/vo/UploadVO.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/DatabaseExportService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/DatabaseExportService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/constant/CommonConstant.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/constant/CommonConstant.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/constant/PatternConstant.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/constant/PatternConstant.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportExcelService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportExcelService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportHtmlService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportHtmlService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportMarkdownService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportMarkdownService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportWordSuperService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/export/ExportWordSuperService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/factory/ExportServiceFactory.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/factory/ExportServiceFactory.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DataExportRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DataExportRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DatabaseExportDataRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DatabaseExportDataRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/FileUtils.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/FileUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/XMLUtils.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/util/XMLUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/resources/template/sub_template_diy.docx](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/resources/template/sub_template_diy.docx)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/resources/template/template.html](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/resources/template/template.html)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/resources/template/template_diy.docx](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/resources/template/template_diy.docx)

</details>



The Data Export subsystem in Chat2DB facilitates the extraction of query results into various formats (CSV, SQL) and the generation of comprehensive database schema documentation (Excel, Word, Markdown, HTML). Additionally, it provides utilities for importing connection configurations from third-party tools like Navicat, DBeaver, and DataGrip.

## Query Result Export (DML Export)

The `RdbDmlExportController` handles the logic for exporting data retrieved via SQL queries. It supports exporting either the current page of results or the entire result set based on the `ExportSizeEnum`.

### Implementation Details
The export process follows these steps:
1. **SQL Preparation**: The controller determines the SQL to execute. If `ExportSizeEnum.CURRENT_PAGE` is selected, it appends `LIMIT` and `OFFSET` clauses to the original SQL [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:87-91]().
2. **Table Identification**: It uses Druid's `SQLUtils` to parse the statement and extract the table name for the output filename [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:98-102]().
3. **Format Handling**:
    - **CSV**: Utilizes `EasyExcel` to stream results directly to the `HttpServletResponse` output stream [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:128-131]().
    - **INSERT**: Generates SQL `INSERT` statements using `SQLExecutor` and the dialect-specific `SqlBuilder` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:154-160]().

### Data Flow: Query Result Export
The following diagram shows the flow from a user request to the file stream.

```mermaid
graph TD
    User["User Request (DataExportRequest)"] --> RdbDmlCtrl["RdbDmlExportController.export()"]
    RdbDmlCtrl --> Context["Chat2DBContext (Connection/MetaData)"]
    RdbDmlCtrl --> SqlExec["SQLExecutor.execute()"]
    SqlExec --> ValueProc["ValueProcessor.getJdbcValue()"]
    ValueProc --> Formatter{ExportTypeEnum}
    Formatter -- "CSV" --> EasyExcel["EasyExcel Writer"]
    Formatter -- "INSERT" --> SqlBuilder["SqlBuilder (Dialect Specific)"]
    EasyExcel --> Response["HttpServletResponse Stream"]
    SqlBuilder --> Response
```
**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:82-118](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/request/DataExportRequest.java:15-44]()

## Schema Documentation Export

Chat2DB allows users to export entire database schemas as documentation. This is orchestrated by the `DatabaseExportService` and its specialized subclasses.

### Key Components
- **DatabaseExportService**: The base class that manages data assembly (columns, indexes) and defines the `generate` template method [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/DatabaseExportService.java:37-114]().
- **ExportTypeEnum**: Defines supported formats: `EXCEL`, `WORD`, `MARKDOWN`, `HTML`, `PDF` [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/ExportTypeEnum.java]().
- **PatternConstant**: Contains the templates for Markdown and HTML generation, including table headers and row separators [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/constant/PatternConstant.java:14-37]().

### Data Assembly
The service transforms `TableVO` objects into `TableParameter` and `IndexInfo` models suitable for document rendering. It clears and populates `listMap` and `indexMap` during each execution [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/DatabaseExportService.java:121-150]().

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/DatabaseExportService.java:1-170](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/constant/PatternConstant.java:1-38]()

## Connection Configuration Import

The `ConverterController` and `ConverterServiceImpl` provide mechanisms to migrate connection metadata from other database clients into Chat2DB's internal H2 storage.

### Supported Formats
| Format | File Extension | Source Tool | Class/Method |
| :--- | :--- | :--- | :--- |
| **NCX** | `.ncx` | Navicat | `ncxUploadFile` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java:42-53]() |
| **DBP** | `.dbp` | DBeaver | `edbpUploadFile` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java:56-66]() |
| **Text** | N/A | DataGrip | `datagripUploadFile` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java:77-80]() |

### Implementation Logic: Navicat Import
1. **Version Detection**: The service reads the XML `Ver` attribute. If `<= 1.1`, it uses `Navicat11Cipher`; otherwise, it uses `Navicat12Cipher` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:116-121]().
2. **Parsing**: Iterates through `Connection` nodes in the XML, extracting host, port, and encrypted passwords [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:125-139]().
3. **Persistence**: Maps extracted properties to `DataSourceDO` entities and saves them via `DataSourceMapper` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:142]().

### Implementation Logic: DBeaver Import
1. **Zip Extraction**: The `.dbp` file is treated as a ZIP archive. The service looks for `meta.xml` and `data-sources.json` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:159-165]().
2. **Credential Decryption**: Uses `DefaultValueEncryptor` (or `DBSValueEncryptor`) to handle DBeaver's specific password encryption [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:11]().

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java:26-83](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/service/impl/ConverterServiceImpl.java:98-170]()

## Code Entity Mapping

This section bridges the gap between the functional export requirements and the specific code entities responsible for execution.

```mermaid
classDiagram
    class RdbDmlExportController {
        +export(DataExportRequest, HttpServletResponse)
        -doExportCsv(sql, response, fileName)
        -doExportInsert(sql, response, fileName, dbType, tableName)
    }
    class ConverterController {
        +ncxUploadFile(MultipartFile)
        +edbpUploadFile(MultipartFile)
        +datagripUploadFile(String)
    }
    class DatabaseExportService {
        <<abstract>>
        +generate(databaseName, outputStream, exportOptions)
        +dataAssemble(databaseName, exportOptions, TableVO)
    }
    class ConverterServiceImpl {
        +uploadFile(File)
        +dbpUploadFile(File)
        -insertDBConfig(configMap)
    }
    
    RdbDmlExportController ..> ExportTypeEnum : uses
    ConverterController --> ConverterService : delegates
    ConverterService <|.. ConverterServiceImpl
    DatabaseExportService <|-- ExportExcelService
    DatabaseExportService <|-- ExportMarkdownService
    DatabaseExportService <|-- ExportHtmlService
```

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/RdbDmlExportController.java:65-118](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ncx/ConverterController.java:29-83](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/doc/DatabaseExportService.java:37-114]()

---

# Page: Settings & Application Configuration

# Settings & Application Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-client/src/blocks/Setting/About/index.less](chat2db-client/src/blocks/Setting/About/index.less)
- [chat2db-client/src/blocks/Setting/About/index.tsx](chat2db-client/src/blocks/Setting/About/index.tsx)
- [chat2db-client/src/blocks/Setting/BaseSetting/index.tsx](chat2db-client/src/blocks/Setting/BaseSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx](chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx)
- [chat2db-client/src/components/BrandLogo/index.tsx](chat2db-client/src/components/BrandLogo/index.tsx)
- [chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.less](chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.less)
- [chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.tsx](chat2db-client/src/components/ConsoleEditor/components/OperationLine/index.tsx)
- [chat2db-client/src/components/CreateDatabase/index.tsx](chat2db-client/src/components/CreateDatabase/index.tsx)
- [chat2db-client/src/components/MonacoEditor/monacoEditorConfig.ts](chat2db-client/src/components/MonacoEditor/monacoEditorConfig.ts)
- [chat2db-client/src/constants/theme.ts](chat2db-client/src/constants/theme.ts)
- [chat2db-client/src/hooks/useTheme.ts](chat2db-client/src/hooks/useTheme.ts)
- [chat2db-client/src/i18n/en-us/setting.ts](chat2db-client/src/i18n/en-us/setting.ts)
- [chat2db-client/src/i18n/index.tsx](chat2db-client/src/i18n/index.tsx)
- [chat2db-client/src/i18n/ja-jp/chat.ts](chat2db-client/src/i18n/ja-jp/chat.ts)
- [chat2db-client/src/i18n/ja-jp/common.ts](chat2db-client/src/i18n/ja-jp/common.ts)
- [chat2db-client/src/i18n/ja-jp/connection.ts](chat2db-client/src/i18n/ja-jp/connection.ts)
- [chat2db-client/src/i18n/ja-jp/dashboard.ts](chat2db-client/src/i18n/ja-jp/dashboard.ts)
- [chat2db-client/src/i18n/ja-jp/editTable.ts](chat2db-client/src/i18n/ja-jp/editTable.ts)
- [chat2db-client/src/i18n/ja-jp/editTableData.ts](chat2db-client/src/i18n/ja-jp/editTableData.ts)
- [chat2db-client/src/i18n/zh-cn/setting.ts](chat2db-client/src/i18n/zh-cn/setting.ts)
- [chat2db-client/src/pages/main/workspace/components/OperationLine/index.tsx](chat2db-client/src/pages/main/workspace/components/OperationLine/index.tsx)
- [chat2db-client/src/service/config.ts](chat2db-client/src/service/config.ts)
- [chat2db-client/src/theme/custom/darkDimmed.less](chat2db-client/src/theme/custom/darkDimmed.less)
- [chat2db-client/src/utils/localStorage.ts](chat2db-client/src/utils/localStorage.ts)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/enums/AiSqlSourceEnum.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/ChatGptConfig.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Team.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/model/Team.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamConverter.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/converter/TeamConverter.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/TeamServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/UserServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/UserServiceImpl.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/config/config/Chat2dbForestConfiguration.java)
- [chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/log/EasyLogSink.java](chat2db-server/chat2db-server-start/src/main/java/ai/chat2db/server/start/log/EasyLogSink.java)
- [chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml](chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-release.yml](chat2db-server/chat2db-server-start/src/main/resources/application-release.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application-test.yml](chat2db-server/chat2db-server-start/src/main/resources/application-test.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/application.yml](chat2db-server/chat2db-server-start/src/main/resources/application.yml)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages.properties)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties)
- [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties](chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest2.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest2.java)
- [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java](chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/temp/SqlTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/LogUtils.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/LogUtils.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/request/TeamCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/team/request/TeamCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/AiConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/request/AISystemConfigRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/data/source/request/DataSourceBaseRequestInfo.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/user/request/UserQueryRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/ApiKeyResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/InviteQrCodeResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/QrCodeResponse.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ValueProcessor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/ConnectionPool.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/SqlSplitter.java)

</details>



Chat2DB provides a comprehensive configuration system spanning the React frontend and Spring Boot backend. This system handles UI personalization (theming, language), AI provider credentials, application-level environment profiles, and internationalization.

## Frontend Configuration & Persistence

The frontend manages user preferences through the `Setting` modal and persists them using `localStorage` for immediate client-side application upon reload.

### Theme and Language Management
Themes (`Light`, `Dark`, `Dark2`) and Languages (`en-us`, `zh-cn`, etc.) are managed via utility functions in `localStorage.ts`. When a user updates these in the `BaseSetting` block, the changes are written to `localStorage` and applied globally via CSS variables or the i18n provider.

| Preference | Key | Types / Options |
| :--- | :--- | :--- |
| Language | `lang` | `en-us`, `zh-cn`, `tr-tr`, `ja-jp` |
| Theme | `theme` | `light`, `dark`, `darkDimmed` |
| Primary Color | `primary-color` | `blue`, `green`, `violet` |

**Key Entities:**
- **`getLang` / `setLang`**: Retrieves or updates the application language [chat2db-client/src/utils/localStorage.ts:5-11]().
- **`getTheme` / `setTheme`**: Manages the visual theme mode [chat2db-client/src/utils/localStorage.ts:13-25]().
- **`BaseSetting`**: The UI component for toggling these values [chat2db-client/src/blocks/Setting/BaseSetting/index.tsx]().

### AI Provider Configuration
The `AISetting` block allows users to configure multiple AI sources. The frontend communicates with the backend `ConfigController` to persist these credentials (API Keys, Hosts) into the system database.

**AI Configuration Flow:**
1. User selects an `AiSqlSourceEnum` (e.g., OPENAI, CHAT2DBAI).
2. User enters credentials in the provider-specific form.
3. Frontend calls `configService.addChatGptSystemConfig` [chat2db-client/src/service/config.ts]().
4. Backend `ConfigController` routes the request based on the provider type to specific save methods like `saveOpenAIConfig` or `saveChat2dbAIConfig` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:64-108]().

### Configuration Data Flow
The following diagram illustrates how configuration moves from the UI to the backend persistence layer.

**UI to Persistence Mapping**
```mermaid
graph TD
    subgraph "Frontend (chat2db-client)"
        A["BaseSetting.tsx"] -- "setLang()" --> B["localStorage"]
        C["AISetting.tsx"] -- "configService.addChatGptSystemConfig()" --> D["ConfigService.ts"]
    end

    subgraph "Backend (chat2db-server)"
        D -- "POST /api/config/system_config/ai" --> E["ConfigController.java"]
        E -- "createOrUpdate()" --> F["ConfigService (Domain)"]
        F -- "MyBatis Mapper" --> G[("H2/Meta Database")]
    end

    subgraph "AI Clients"
        E -- "OpenAIClient.refresh()" --> H["OpenAIClient.java"]
        E -- "Chat2dbAIClient.refresh()" --> I["Chat2dbAIClient.java"]
    end
```
**Sources:** [chat2db-client/src/utils/localStorage.ts:5-25](), [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:64-108](), [chat2db-client/src/service/config.ts]().

---

## Backend Application Configuration

The backend uses Spring Boot profiles and standard `.yml` files to manage environment-specific settings.

### Application Profiles
Chat2DB defines three primary profiles:
- **`dev`**: Used for local development, typically points to local H2 instances and enables debug logging [chat2db-server/chat2db-server-start/src/main/resources/application-dev.yml]().
- **`test`**: Configured for integration testing environments [chat2db-server/chat2db-server-start/src/main/resources/application-test.yml]().
- **`release`**: Optimized for production deployment [chat2db-server/chat2db-server-start/src/main/resources/application-release.yml]().

The active profile is controlled in the main `application.yml` via `spring.profiles.active` [chat2db-server/chat2db-server-start/src/main/resources/application.yml:4]().

### Global Properties
The `Chat2dbProperties` class maps configurations from the `chat2db` prefix in YAML files, such as gateway URLs for AI services [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/config/Chat2dbProperties.java]().

---

## Internationalization (i18n)

Chat2DB implements a dual-layer i18n system for the frontend UI and backend error messages.

### Frontend i18n
The frontend uses a key-based system defined in `chat2db-client/src/i18n/`.
- **Definition**: Files like `en-us/setting.ts` map keys like `setting.title.aiSource` to localized strings [chat2db-client/src/i18n/en-us/setting.ts:18]().
- **Usage**: The `i18n()` function is used within React components to retrieve strings based on the current `localStorage` language setting [chat2db-client/src/blocks/Setting/About/index.tsx:3]().

### Backend i18n
The backend uses Spring's `MessageSource` mechanism with properties files located in `src/main/resources/i18n/`.
- **Files**: `messages.properties` (default), `messages_zh_CN.properties`, `messages_en_US.properties`.
- **Utility**: `I18nUtils.getMessage(key)` is used to fetch localized strings for exceptions and logs [chat2db-server/chat2db-server-tools/chat2db-server-tools-common/src/main/java/ai/chat2db/server/tools/common/util/I18nUtils.java]().
- **Configuration**: The basename is set to `i18n/messages` with UTF-8 encoding in the main YAML [chat2db-server/chat2db-server-start/src/main/resources/application.yml:8-11]().

**Backend i18n Key Examples:**
| Key | English Value | Chinese Value |
| :--- | :--- | :--- |
| `common.systemError` | An exception occurs... | 系统发生异常... |
| `connection.error` | Connection failed... | 数据库链接异常... |
| `settings.permissionDeniedForAiConfig` | Please contact admin... | 请联系管理员... |

**Sources:** [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_en_US.properties](), [chat2db-server/chat2db-server-start/src/main/resources/i18n/messages_zh_CN.properties](), [chat2db-client/src/i18n/en-us/setting.ts]().

---

## Update Detection & About Modal

The `About` and `UpdateDetection` components manage application versioning and lifecycle.

### Versioning Logic
- **Current Version**: Stored in the `__APP_VERSION__` global constant.
- **Check Update**: The `UpdateDetection` component calls `configService.getLatestVersion` to compare the local version with the remote version using `compareVersion` [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx:51-71]().
- **Persistence**: The last acknowledged version is stored in `localStorage` under `last-latest-version` to prevent redundant notifications [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx:74-80]().

### Update States
The system tracks the update lifecycle via `UpdatedStatusEnum`:
- `NOT_UPDATED`: Initial state.
- `UPDATING`: Download in progress.
- `UPDATED`: Download complete, pending restart.
- `TIMEOUT` / `UPDATE_FAILED`: Error states.

**Update Management Flow**
```mermaid
graph LR
    subgraph "UpdateDetection.tsx"
        V1["checkUpdate()"] -- "compareVersion" --> V2{"needUpdate?"}
        V2 -- "Yes" --> V3["openNotificationManual()"]
        V2 -- "Auto" --> V4["openDownload()"]
    end

    subgraph "About/index.tsx"
        V5["restartApp()"] -- "electronApi.quitApp()" --> V6["Electron Main Process"]
    end

    V4 -- "Poll Status" --> V7["isUpdateSuccess()"]
    V7 -- "Success" --> V5
```
**Sources:** [chat2db-client/src/blocks/Setting/UpdateDetection/index.tsx:10-21](), [chat2db-client/src/blocks/Setting/About/index.tsx:46-48]().

---

## ConfigService (Backend Service)

The `ConfigService` is the central domain service for managing system-wide settings stored in the database.

- **`createOrUpdate`**: Takes a `SystemConfigParam` (code and content) and persists it. This is used for everything from AI keys to proxy settings [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:48-56]().
- **AI Specific Logic**: When AI configurations are updated, the service triggers a `refresh()` on the corresponding AI client (e.g., `OpenAIClient.refresh()`) to re-initialize the HTTP clients with new credentials [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:146]().

**Sources:** [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/config/ConfigController.java:42-165]().

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat2db-server/.apifox-helper.properties](chat2db-server/.apifox-helper.properties)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/DropParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/DropParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardCreateParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/dashboard/DashboardCreateParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DatabaseCreateParam.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/param/datasource/DatabaseCreateParam.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ConfigServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/ConfigServiceImpl.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ChartServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ChartServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ConfigServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ConfigServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ConsoleServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/ConsoleServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DashboardServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DashboardServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceAccessBusinessServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceAccessBusinessServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceAccessServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceAccessServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DatabaseServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DatabaseServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DlTemplateServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DlTemplateServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/EnvironmentServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/EnvironmentServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/FunctionServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/FunctionServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/JdbcDriverServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/JdbcDriverServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/OperationLogServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/OperationLogServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/OperationServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/OperationServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/TableServiceTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/TableServiceTest.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/DialectProperties.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/DialectProperties.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/MariadbDialectProperties.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/MariadbDialectProperties.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/MongodbDialectProperties.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/MongodbDialectProperties.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/MysqlDialectProperties.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/MysqlDialectProperties.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/OracleDialectProperties.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/OracleDialectProperties.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/PostgresqlDialectProperties.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/PostgresqlDialectProperties.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/TestUtils.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/TestUtils.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java)
- [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/domain/data/service/TableOperationsTest.java](chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/domain/data/service/TableOperationsTest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/pom.xml](chat2db-server/chat2db-server-web/chat2db-server-admin-api/pom.xml)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/converter/DataSourceAdminConverter.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/converter/DataSourceAdminConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/request/DataSourceCloneRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/request/DataSourceCloneRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/request/DataSourceCreateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/request/DataSourceCreateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/request/DataSourceUpdateRequest.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/request/DataSourceUpdateRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/vo/DataSourceAccessPageQueryVO.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/vo/DataSourceAccessPageQueryVO.java)
- [chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/vo/DataSourcePageQueryVO.java](chat2db-server/chat2db-server-web/chat2db-server-admin-api/src/main/java/ai/chat2db/server/admin/api/controller/datasource/vo/DataSourcePageQueryVO.java)
- [chat2db-server/chat2db-server-web/pom.xml](chat2db-server/chat2db-server-web/pom.xml)

</details>



The Chat2DB test infrastructure provides a robust framework for validating database operations across multiple dialects, ensuring service-level integrity, and maintaining the persistence layer through automated code generation. The system leverages Spring Boot's test context to perform integration testing across the layered architecture.

## Test Infrastructure Overview

The testing environment is primarily contained within the `chat2db-server-start` and `chat2db-server-test` modules. It utilizes JUnit 5 and Spring Boot Test to simulate real-world application execution, including database connection pooling and SSH tunneling.

### Core Test Components
*   **BaseTest / TestApplication**: Provides the Spring Boot context and utility methods for simulating user sessions [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/TableServiceTest.java:29-32]().
*   **DialectProperties**: An interface used to define database-specific connection strings, DDL, and DML for cross-database testing [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/DialectProperties.java:1-10]().
*   **TestUtils**: A utility class for building the `Chat2DBContext` and managing `ConnectInfo` during test execution [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/TestUtils.java:12-55]().

### Data Flow: Dialect-Specific Integration Testing

The following diagram illustrates how the test suite iterates through multiple database dialects to validate service logic.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Execution Context"
        A["TestClass (e.g., TableServiceTest)"] -- "Injects" --> B["List<DialectProperties>"]
        A -- "Calls" --> C["userLoginIdentity()"]
    end

    subgraph "Dialect Loop"
        B --> D["OracleDialectProperties"]
        B --> E["PostgresqlDialectProperties"]
        B --> F["MysqlDialectProperties"]
    end

    D & E & F -- "Pass to" --> G["TestUtils.buildContext()"]
    G -- "Populates" --> H["Chat2DBContext (ThreadLocal)"]
    H -- "Used by" --> I["TableService / DataSourceService"]
    I -- "Executes against" --> J["Target Database Instance"]
```
Sources: [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/TableServiceTest.java:31-45](), [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/TestUtils.java:48-55]()

## Service-Level Tests

Service tests validate the domain logic by calling service interfaces and asserting the state of the system.

### TableServiceTest
Validates metadata operations including table creation, dropping, and querying across dialects. It uses `ShowCreateTableParam` to verify that the generated DDL matches the expected dialect syntax [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/TableServiceTest.java:38-77]().

### DataSourceServiceTest
Tests the lifecycle of database connections. Key functions tested include:
*   `preConnect`: Validates connection parameters before persistence [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceServiceTest.java:145-160]().
*   `connect`: Tests actual JDBC connection establishment [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceServiceTest.java:166-167]().
*   `updateWithPermission`: Ensures access control is respected during configuration changes [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceServiceTest.java:55-69]().

### DlTemplateServiceTest
Focuses on Data Language (DL) execution. It tests the `execute` and `executeUpdate` methods by passing SQL strings and verifying `ExecuteResult` objects [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DlTemplateServiceTest.java:43-80]().

## Dialect Test Properties

To support polymorphic testing, each supported database implements the `DialectProperties` interface. This allows the same test logic to run against different SQL engines.

| Dialect | Class | Sample URL |
| :--- | :--- | :--- |
| **Oracle** | `OracleDialectProperties` | `jdbc:oracle:thin:@localhost:1521:XE` |
| **PostgreSQL** | `PostgresqlDialectProperties` | `jdbc:postgresql://localhost:5431/ali_dbhub_test` |

Classes like `OracleDialectProperties` provide methods such as `getCrateTableSql` and `getInsertSql` to provide the correct syntax for the specific database engine [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/OracleDialectProperties.java:43-50](), [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/PostgresqlDialectProperties.java:52-62]().

## MyBatis Mapper Generation

The `MybatisGeneratorTest` is a specialized test class used to generate repository entities (`DO` objects) and MyBatis XML mappers from the internal H2 database schema.

**Mapper Generation Logic**
```mermaid
graph LR
    subgraph "Generator Config"
        A["MybatisGeneratorTest"] -- "Configures" --> B["FastAutoGenerator"]
        B -- "Sets Output" --> C["chat2db-server-domain-repository"]
    end

    subgraph "Database Source"
        D["H2 (chat2db_dev/test)"] -- "Reads Metadata" --> B
    end

    subgraph "Generated Artifacts"
        B -- "Creates" --> E["%sDO.java (Entities)"]
        B -- "Creates" --> F["Mapper.java (Interfaces)"]
        B -- "Creates" --> G["Mapper.xml (SQL)"]
    end
```
Sources: [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java:34-59](), [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java:103-119]()

Key configuration in `doGenerator`:
*   **Output Directory**: Targets the `chat2db-server-domain-repository` module [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java:64-69]().
*   **Naming Strategy**: Uses the `%sDO` format for entity classes [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java:108]().
*   **Template Engine**: Utilizes `FreemarkerTemplateEngine` [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java:121]().

## chat2db-server-test Module

The `chat2db-server-test` module contains higher-level integration tests that simulate end-to-end flows. For example, `TableOperationsTest` performs a full sequence:
1.  Establishing a connection via `DataSourceService.preConnect` [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/domain/data/service/TableOperationsTest.java:85]().
2.  Creating a console session via `ConsoleService.createConsole` [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/domain/data/service/TableOperationsTest.java:92]().
3.  Executing DDL via `DlTemplateService` [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/domain/data/service/TableOperationsTest.java:100]().
4.  Verifying the table structure using `TableService.pageQuery` and `TableService.queryColumns` [chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/domain/data/service/TableOperationsTest.java:126-144]().

Sources:
* `chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/TableServiceTest.java`
* `chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/core/DataSourceServiceTest.java`
* `chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/dialect/TestUtils.java`
* `chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/mybatis/MybatisGeneratorTest.java`
* `chat2db-server/chat2db-server-test/src/test/java/ai/chat2db/server/test/domain/data/service/TableOperationsTest.java`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_test.yml](.github/workflows/release_test.yml)
- [.github/workflows/release_test_2.yml](.github/workflows/release_test_2.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG_CN.md](CHANGELOG_CN.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [chat2db-client/.vscode/settings.json](chat2db-client/.vscode/settings.json)
- [chat2db-client/readme.md](chat2db-client/readme.md)
- [chat2db-client/src/blocks/Setting/AiSetting/index.tsx](chat2db-client/src/blocks/Setting/AiSetting/index.tsx)
- [chat2db-client/src/blocks/Setting/index.less](chat2db-client/src/blocks/Setting/index.less)
- [chat2db-client/src/blocks/Setting/index.tsx](chat2db-client/src/blocks/Setting/index.tsx)
- [chat2db-client/src/components/DraggableContainer/index.tsx](chat2db-client/src/components/DraggableContainer/index.tsx)
- [chat2db-client/src/components/ExecuteSQL/index.tsx](chat2db-client/src/components/ExecuteSQL/index.tsx)
- [chat2db-client/src/components/MyNotification/index.less](chat2db-client/src/components/MyNotification/index.less)
- [chat2db-client/src/components/MyNotification/index.tsx](chat2db-client/src/components/MyNotification/index.tsx)
- [chat2db-client/src/components/Popularize/index.less](chat2db-client/src/components/Popularize/index.less)
- [chat2db-client/src/components/Popularize/index.tsx](chat2db-client/src/components/Popularize/index.tsx)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.less](chat2db-client/src/components/SearchResult/components/TableBox/index.less)
- [chat2db-client/src/components/SearchResult/components/TableBox/index.tsx](chat2db-client/src/components/SearchResult/components/TableBox/index.tsx)
- [chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts](chat2db-client/src/components/SearchResult/hooks/useCurdTableData.ts)
- [chat2db-client/src/components/SearchResult/index.less](chat2db-client/src/components/SearchResult/index.less)
- [chat2db-client/src/components/SearchResult/index.tsx](chat2db-client/src/components/SearchResult/index.tsx)
- [chat2db-client/src/components/Tabs/index.less](chat2db-client/src/components/Tabs/index.less)
- [chat2db-client/src/components/Tabs/index.tsx](chat2db-client/src/components/Tabs/index.tsx)
- [chat2db-client/src/constants/chat.ts](chat2db-client/src/constants/chat.ts)
- [chat2db-client/src/hooks/index.ts](chat2db-client/src/hooks/index.ts)
- [chat2db-client/src/i18n/en-us/common.ts](chat2db-client/src/i18n/en-us/common.ts)
- [chat2db-client/src/i18n/zh-cn/common.ts](chat2db-client/src/i18n/zh-cn/common.ts)
- [chat2db-client/src/layouts/init/registerNotification.ts](chat2db-client/src/layouts/init/registerNotification.ts)
- [chat2db-client/src/main/index.js](chat2db-client/src/main/index.js)
- [chat2db-client/src/main/menu.js](chat2db-client/src/main/menu.js)
- [chat2db-client/src/main/preload.js](chat2db-client/src/main/preload.js)
- [chat2db-client/src/main/utils.js](chat2db-client/src/main/utils.js)
- [chat2db-client/src/pages/demo/index.tsx](chat2db-client/src/pages/demo/index.tsx)
- [chat2db-client/src/pages/main/dashboard/index.less](chat2db-client/src/pages/main/dashboard/index.less)
- [chat2db-client/src/pages/main/index.less](chat2db-client/src/pages/main/index.less)
- [chat2db-client/src/pages/main/index.tsx](chat2db-client/src/pages/main/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.less](chat2db-client/src/pages/main/workspace/components/SaveList/index.less)
- [chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx](chat2db-client/src/pages/main/workspace/components/SaveList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.less](chat2db-client/src/pages/main/workspace/components/TableList/index.less)
- [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx](chat2db-client/src/pages/main/workspace/components/TableList/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.less)
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx](chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx)
- [chat2db-client/src/service/ai.ts](chat2db-client/src/service/ai.ts)
- [chat2db-client/src/service/base.ts](chat2db-client/src/service/base.ts)
- [chat2db-client/src/service/outside.ts](chat2db-client/src/service/outside.ts)
- [chat2db-client/src/service/sql.ts](chat2db-client/src/service/sql.ts)
- [chat2db-client/src/styles/antd.less](chat2db-client/src/styles/antd.less)
- [chat2db-client/src/styles/global.less](chat2db-client/src/styles/global.less)
- [chat2db-client/src/theme/custom/light.less](chat2db-client/src/theme/custom/light.less)
- [chat2db-client/src/typings/ai.ts](chat2db-client/src/typings/ai.ts)
- [chat2db-client/src/typings/common.ts](chat2db-client/src/typings/common.ts)
- [chat2db-client/src/typings/main.ts](chat2db-client/src/typings/main.ts)
- [chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/clickhouse.json](chat2db-server/chat2db-plugins/chat2db-clickhouse/src/main/java/ai/chat2db/plugin/clickhouse/clickhouse.json)
- [chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/db2.json](chat2db-server/chat2db-plugins/chat2db-db2/src/main/java/ai/chat2db/plugin/db2/db2.json)
- [chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/dm.json](chat2db-server/chat2db-plugins/chat2db-dm/src/main/java/ai/chat2db/plugin/dm/dm.json)
- [chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/h2.json](chat2db-server/chat2db-plugins/chat2db-h2/src/main/java/ai/chat2db/plugin/h2/h2.json)
- [chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/hive.json](chat2db-server/chat2db-plugins/chat2db-hive/src/main/java/ai/chat2db/plugin/hive/hive.json)
- [chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/kingbase.json](chat2db-server/chat2db-plugins/chat2db-kingbase/src/main/java/ai/chat2db/plugin/kingbase/kingbase.json)
- [chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/mariadb.json](chat2db-server/chat2db-plugins/chat2db-mariadb/src/main/java/ai/chat2db/plugin/mariadb/mariadb.json)
- [chat2db-server/chat2db-plugins/chat2db-mongodb/src/main/java/ai/chat2db/plugin/mongodb/mongodb.json](chat2db-server/chat2db-plugins/chat2db-mongodb/src/main/java/ai/chat2db/plugin/mongodb/mongodb.json)
- [chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/mysql.json](chat2db-server/chat2db-plugins/chat2db-mysql/src/main/java/ai/chat2db/plugin/mysql/mysql.json)
- [chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/oceanbase.json](chat2db-server/chat2db-plugins/chat2db-oceanbase/src/main/java/ai/chat2db/plugin/oceanbase/oceanbase.json)
- [chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/oracle.json](chat2db-server/chat2db-plugins/chat2db-oracle/src/main/java/ai/chat2db/plugin/oracle/oracle.json)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/PostgreSQLMetaData.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/builder/PostgreSQLSqlBuilder.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SQLConst.java)
- [chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java](chat2db-server/chat2db-plugins/chat2db-postgresql/src/main/java/ai/chat2db/plugin/postgresql/consts/SequenceCommonConst.java)
- [chat2db-server/chat2db-plugins/chat2db-presto/src/main/java/ai/chat2db/plugin/presto/presto.json](chat2db-server/chat2db-plugins/chat2db-presto/src/main/java/ai/chat2db/plugin/presto/presto.json)
- [chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/sqlserver.json](chat2db-server/chat2db-plugins/chat2db-sqlserver/src/main/java/ai/chat2db/plugin/sqlserver/sqlserver.json)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-api/src/main/java/ai/chat2db/server/domain/api/service/SequenceService.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/impl/SequenceServiceImpl.java)
- [chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java](chat2db-server/chat2db-server-domain/chat2db-server-domain-core/src/main/java/ai/chat2db/server/domain/core/util/DesUtil.java)
- [chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java](chat2db-server/chat2db-server-start/src/test/java/ai/chat2db/server/start/test/druid/SqlUtilsTest.java)
- [chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java](chat2db-server/chat2db-server-tools/chat2db-server-tools-base/src/main/java/ai/chat2db/server/tools/base/constant/SymbolConstant.java)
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
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/SequenceController.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/rdb/converter/RdbWebConverter.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/model/EsTableSchema.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/model/EsTableSchema.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/EsTableSchemaRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/EsTableSchemaRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/TableSchemaRequest.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/request/TableSchemaRequest.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/EsTableSchemaResponse.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/response/EsTableSchemaResponse.java)
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java](chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/ws/WsServer.java)
- [chat2db-server/chat2db-spi/pom.xml](chat2db-server/chat2db-spi/pom.xml)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/jdbc/DefaultMetaService.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/model/Sequence.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/MyUserInfo.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/ssh/SSHManager.java)
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java](chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout Chat2DB. It serves as a reference for onboarding engineers to understand the mapping between conceptual features and their technical implementations.

## Core System Concepts

### 1. Workspace
The primary user interface where database interaction occurs. It is composed of a navigation sidebar (`WorkspaceLeft`), a central editor/tab area (`WorkspaceTabs`), and an optional extension panel (`WorkspaceExtend`).

*   **Code Entities**:
    *   `WorkspaceLeft`: Manages the database object tree [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx:1-50]().
    *   `WorkspaceRight`: Container for tabs and the right-side extension panel [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx:13-53]().
    *   `WorkspaceTabs`: Manages the lifecycle of SQL consoles and table editors [chat2db-client/src/pages/main/workspace/components/WorkspaceTabs/index.tsx]().

### 2. SPI (Service Provider Interface)
The backend abstraction layer that allows Chat2DB to support multiple database dialects (MySQL, PostgreSQL, Oracle, etc.) using a unified interface.

*   **Code Entities**:
    *   `MetaData`: Interface for retrieving database metadata (tables, columns, etc.) [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/MetaData.java]().
    *   `SQLExecutor`: The core engine for executing SQL and processing `ResultSet` into front-end compatible formats [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:41-46]().
    *   `JdbcUtils`: Utility for connection lifecycle management [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/util/JdbcUtils.java]().

### 3. AI Provider Client
Backend adapters for various Large Language Models (LLMs) used for NL2SQL and SQL optimization.

*   **Code Entities**:
    *   `ChatController`: The entry point for AI requests, handling SSE (Server-Sent Events) streaming [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:91-144]().
    *   `Chat2dbAIClient`: Implementation for Chat2DB's proprietary AI service [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/chat2db/client/Chat2dbAIClient.java]().
    *   `GatewayClientService`: Interface for communicating with the Chat2DB cloud gateway [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/http/GatewayClientService.java]().

---

## Technical Terminology Mapping

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Console** | A persistent or temporary SQL editor tab within the Workspace. | `ConsoleEditor`, `OperationSavedController` |
| **DML/DDL Execute** | Backend endpoints for executing Data Manipulation or Definition Language. | `RdbDmlController`, `RdbDdlController` |
| **SSE Streaming** | Server-Sent Events used to stream AI responses to the frontend. | `SseEmitter` in `ChatController` [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:144]() |
| **Sidecar JRE** | A bundled Java Runtime Environment included in desktop builds to ensure the backend runs without system-wide Java. | `.github/workflows/release.yml:49-76]()` |
| **Electron Bridge** | The IPC mechanism (`electronApi`) used by the React frontend to communicate with the Electron main process. | `chat2db-client/src/main/preload.js` |

---

## Domain Logic Diagrams

### Natural Language to SQL (NL2SQL) Flow
This diagram bridges the user's natural language input to the code entities responsible for generating and executing SQL.

```mermaid
graph TD
    User["User Input (Natural Language)"] --> ChatInput["ChatInput Component"]
    ChatInput --> AIService["ai.ts (Frontend Service)"]
    AIService --> ChatController["ChatController (Backend)"]
    
    subgraph "AI Context Construction"
        ChatController --> PromptType["PromptType (SQL_GENERATION)"]
        ChatController --> GatewayClient["GatewayClientService (Schema Context)"]
    end
    
    ChatController --> AIClient["Chat2dbAIClient / OpenAIClient"]
    AIClient --> SSE["SseEmitter (Streaming Response)"]
    SSE --> Console["ConsoleEditor (SQL Result)"]
    
    Sources: [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java:91-144](), [chat2db-client/src/service/ai.ts]()
```

### Database Object Retrieval (Metadata Flow)
This diagram illustrates how the frontend tree component fetches metadata through the SPI layer.

```mermaid
graph LR
    Tree["TableList (Frontend Tree)"] --> SQLService["sql.ts: getTableList"]
    SQLService --> TableController["TableController (REST)"]
    TableController --> TableService["TableServiceImpl (Domain)"]
    TableService --> Context["Chat2DBContext (Connection Info)"]
    TableService --> MetaData["MetaData Implementation (e.g., PostgreSQLMetaData)"]
    MetaData --> JDBC["JdbcUtils / SQLExecutor"]
    JDBC --> DB[("Target Database")]

    Sources: [chat2db-client/src/pages/main/workspace/components/TableList/index.tsx](), [chat2db-client/src/service/sql.ts:48](), [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java:178-185]()
```

---

## Build and Deployment Terms

### Desktop vs. Web Build
*   **Web Build**: Assets are packaged into the `chat2db-server-start.jar` under `static/front` [github/workflows/release.yml:148-149]().
*   **Desktop Build**: Uses `electron-builder` to package the React frontend, the Spring Boot JAR, and a bundled JRE into an executable (.exe, .dmg, .AppImage) [github/workflows/release.yml:183-205]().

### Versioning
*   **App Version**: Passed during build time via `--app_version` and injected into the frontend and backend [github/workflows/release_test.yml:104]().
*   **Release Tags**: GitHub Actions trigger on tags matching `v*` to initiate the production release pipeline [github/workflows/release.yml:8-9]().

**Sources:**
- [chat2db-client/src/pages/main/index.tsx]()
- [chat2db-client/src/pages/main/workspace/components/WorkspaceLeft/index.tsx]()
- [chat2db-client/src/pages/main/workspace/components/WorkspaceRight/index.tsx]()
- [chat2db-server/chat2db-server-web/chat2db-server-web-api/src/main/java/ai/chat2db/server/web/api/controller/ai/ChatController.java]()
- [chat2db-server/chat2db-spi/src/main/java/ai/chat2db/spi/sql/SQLExecutor.java]()
- [chat2db-client/src/service/sql.ts]()
- [.github/workflows/release.yml]()
- [.github/workflows/release_test.yml]()