<!-- source: DeepWiki mcp.deepwiki.com · repo OtterMind/Chat2DB · page 10 Testing · fetched 2026-11-19 -->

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

