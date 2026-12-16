<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 1 Chat2DB Overview · fetched 2026-11-19 -->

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

