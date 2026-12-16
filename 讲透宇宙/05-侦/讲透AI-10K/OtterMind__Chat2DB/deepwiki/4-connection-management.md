<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 4 Connection Management · fetched 2026-11-19 -->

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

