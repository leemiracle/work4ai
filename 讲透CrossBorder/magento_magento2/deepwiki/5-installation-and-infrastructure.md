<!-- source: DeepWiki mcp.deepwiki.com · repo magento/magento2 · page 5 Installation and Infrastructure · fetched 2026-11-17 -->

# Installation and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/code/Magento/Analytics/Cron/SignUp.php](app/code/Magento/Analytics/Cron/SignUp.php)
- [app/code/Magento/Analytics/Cron/Update.php](app/code/Magento/Analytics/Cron/Update.php)
- [app/code/Magento/Analytics/Setup/Patch/Data/ActivateDataCollection.php](app/code/Magento/Analytics/Setup/Patch/Data/ActivateDataCollection.php)
- [app/code/Magento/Analytics/Setup/Patch/Data/PrepareInitialConfig.php](app/code/Magento/Analytics/Setup/Patch/Data/PrepareInitialConfig.php)
- [app/code/Magento/Config/App/Config/ReloadConfig.php](app/code/Magento/Config/App/Config/ReloadConfig.php)
- [app/code/Magento/Config/App/Config/Type/System.php](app/code/Magento/Config/App/Config/Type/System.php)
- [app/code/Magento/Config/Plugin/Framework/App/Cache/TypeList/WarmConfigCache.php](app/code/Magento/Config/Plugin/Framework/App/Cache/TypeList/WarmConfigCache.php)
- [app/code/Magento/Config/etc/di.xml](app/code/Magento/Config/etc/di.xml)
- [app/code/Magento/Sales/Controller/Adminhtml/Order/Create/ConfigureProductToAdd.php](app/code/Magento/Sales/Controller/Adminhtml/Order/Create/ConfigureProductToAdd.php)
- [app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Create/ConfigureProductToAddTest.php](app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Create/ConfigureProductToAddTest.php)
- [app/code/Magento/SalesRule/Model/ResourceModel/Rule/DateApplier.php](app/code/Magento/SalesRule/Model/ResourceModel/Rule/DateApplier.php)
- [app/code/Magento/Store/App/Config/Source/InitialConfigSource.php](app/code/Magento/Store/App/Config/Source/InitialConfigSource.php)
- [app/code/Magento/Store/Model/Config/ReloadDeploymentConfig.php](app/code/Magento/Store/Model/Config/ReloadDeploymentConfig.php)
- [app/code/Magento/Translation/App/Config/ReloadConfig.php](app/code/Magento/Translation/App/Config/ReloadConfig.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/Catalog/Product/ProductCategoriesTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/Catalog/Product/ProductCategoriesTest.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/AbstractDataFixture.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/AbstractDataFixture.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/AppIsolation.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/AppIsolation.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/Cache.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/Cache.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/ComponentRegistrarFixture.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/ComponentRegistrarFixture.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/DataFixture.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/DataFixture.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/DataFixtureBeforeTransaction.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/DataFixtureBeforeTransaction.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/DbIsolation.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/DbIsolation.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/ExceptionHandler.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/ExceptionHandler.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/IndexerDimensionMode.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/IndexerDimensionMode.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/Parser/AppIsolation.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/Parser/AppIsolation.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/Parser/DbIsolation.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/Parser/DbIsolation.php)
- [dev/tests/integration/framework/Magento/TestFramework/Annotation/TestsIsolation.php](dev/tests/integration/framework/Magento/TestFramework/Annotation/TestsIsolation.php)
- [dev/tests/integration/framework/Magento/TestFramework/Bootstrap/DocBlock.php](dev/tests/integration/framework/Magento/TestFramework/Bootstrap/DocBlock.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/ExecutionState.php](dev/tests/integration/framework/Magento/TestFramework/Event/ExecutionState.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/Magento.php](dev/tests/integration/framework/Magento/TestFramework/Event/Magento.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/PhpUnit.php](dev/tests/integration/framework/Magento/TestFramework/Event/PhpUnit.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/Subscribers.php](dev/tests/integration/framework/Magento/TestFramework/Event/Subscribers.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/TestErroredSubscriber.php](dev/tests/integration/framework/Magento/TestFramework/Event/TestErroredSubscriber.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/TestFinishedSubscriber.php](dev/tests/integration/framework/Magento/TestFramework/Event/TestFinishedSubscriber.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/TestPreparedSubscriber.php](dev/tests/integration/framework/Magento/TestFramework/Event/TestPreparedSubscriber.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/TestPreprationStartedSubscriber.php](dev/tests/integration/framework/Magento/TestFramework/Event/TestPreprationStartedSubscriber.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/TestSkippedSubscriber.php](dev/tests/integration/framework/Magento/TestFramework/Event/TestSkippedSubscriber.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/TestSuitEndSubscriber.php](dev/tests/integration/framework/Magento/TestFramework/Event/TestSuitEndSubscriber.php)
- [dev/tests/integration/framework/Magento/TestFramework/Event/TestSuitStartedSubscriber.php](dev/tests/integration/framework/Magento/TestFramework/Event/TestSuitStartedSubscriber.php)
- [dev/tests/integration/framework/Magento/TestFramework/Fixture/Cache.php](dev/tests/integration/framework/Magento/TestFramework/Fixture/Cache.php)
- [dev/tests/integration/framework/Magento/TestFramework/Fixture/DataFixtureBeforeTransaction.php](dev/tests/integration/framework/Magento/TestFramework/Fixture/DataFixtureBeforeTransaction.php)
- [dev/tests/integration/framework/Magento/TestFramework/Fixture/Parser/Cache.php](dev/tests/integration/framework/Magento/TestFramework/Fixture/Parser/Cache.php)
- [dev/tests/integration/framework/Magento/TestFramework/Isolation/FlushDataFixtureStorage.php](dev/tests/integration/framework/Magento/TestFramework/Isolation/FlushDataFixtureStorage.php)
- [dev/tests/integration/framework/Magento/TestFramework/Workaround/Cleanup/TestCaseProperties.php](dev/tests/integration/framework/Magento/TestFramework/Workaround/Cleanup/TestCaseProperties.php)
- [dev/tests/integration/testsuite/Magento/Analytics/Cron/UpdateTest.php](dev/tests/integration/testsuite/Magento/Analytics/Cron/UpdateTest.php)
- [dev/tests/integration/testsuite/Magento/Analytics/Model/Config/Backend/EnabledTest.php](dev/tests/integration/testsuite/Magento/Analytics/Model/Config/Backend/EnabledTest.php)
- [dev/tests/integration/testsuite/Magento/Analytics/_files/enabled_subscription_with_invalid_token.php](dev/tests/integration/testsuite/Magento/Analytics/_files/enabled_subscription_with_invalid_token.php)
- [dev/tests/integration/testsuite/Magento/Analytics/_files/enabled_subscription_with_invalid_token_rollback.php](dev/tests/integration/testsuite/Magento/Analytics/_files/enabled_subscription_with_invalid_token_rollback.php)
- [dev/tests/integration/testsuite/Magento/Backend/Block/Widget/Form/ContainerTest.php](dev/tests/integration/testsuite/Magento/Backend/Block/Widget/Form/ContainerTest.php)
- [dev/tests/integration/testsuite/Magento/Config/App/Config/Type/SystemTest.php](dev/tests/integration/testsuite/Magento/Config/App/Config/Type/SystemTest.php)
- [dev/tests/integration/testsuite/Magento/Framework/Lock/Backend/CacheTest.php](dev/tests/integration/testsuite/Magento/Framework/Lock/Backend/CacheTest.php)
- [dev/tests/integration/testsuite/Magento/Framework/Lock/Backend/DatabaseTest.php](dev/tests/integration/testsuite/Magento/Framework/Lock/Backend/DatabaseTest.php)
- [dev/tests/integration/testsuite/Magento/Review/Controller/CaseCheckAddingProductReviewTest.php](dev/tests/integration/testsuite/Magento/Review/Controller/CaseCheckAddingProductReviewTest.php)
- [dev/tests/integration/testsuite/Magento/Review/_files/config.php](dev/tests/integration/testsuite/Magento/Review/_files/config.php)
- [dev/tests/integration/testsuite/Magento/Review/_files/disable_config.php](dev/tests/integration/testsuite/Magento/Review/_files/disable_config.php)
- [dev/tests/integration/testsuite/Magento/Store/App/Config/Source/InitialConfigSourceTest.php](dev/tests/integration/testsuite/Magento/Store/App/Config/Source/InitialConfigSourceTest.php)
- [dev/tests/integration/testsuite/Magento/Store/_files/dump_config.php](dev/tests/integration/testsuite/Magento/Store/_files/dump_config.php)
- [dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/constraint_modification.mariadb10427.php](dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/constraint_modification.mariadb10427.php)
- [dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/rollback.mariadb10427.php](dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/rollback.mariadb10427.php)
- [dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/table_removal.mariadb10427.php](dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/table_removal.mariadb10427.php)
- [dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/table_rename.mariadb10427.php](dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule1/fixture/declarative_installer/table_rename.mariadb10427.php)
- [dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule2/fixture/shards.mariadb10427.php](dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule2/fixture/shards.mariadb10427.php)
- [dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule9/fixture/declarative_installer/disabling_tables.mariadb10427.php](dev/tests/setup-integration/_files/Magento/TestSetupDeclarationModule9/fixture/declarative_installer/disabling_tables.mariadb10427.php)
- [dev/tests/setup-integration/framework/Magento/TestFramework/Annotation/CopyModules.php](dev/tests/setup-integration/framework/Magento/TestFramework/Annotation/CopyModules.php)
- [dev/tests/setup-integration/framework/Magento/TestFramework/Annotation/DataProviderFromFile.php](dev/tests/setup-integration/framework/Magento/TestFramework/Annotation/DataProviderFromFile.php)
- [dev/tests/setup-integration/framework/Magento/TestFramework/Annotation/SchemaFixture.php](dev/tests/setup-integration/framework/Magento/TestFramework/Annotation/SchemaFixture.php)
- [dev/tests/setup-integration/framework/Magento/TestFramework/TestCase/SetupTestCase.php](dev/tests/setup-integration/framework/Magento/TestFramework/TestCase/SetupTestCase.php)
- [lib/internal/Magento/Framework/App/State/ReloadProcessor.php](lib/internal/Magento/Framework/App/State/ReloadProcessor.php)
- [lib/internal/Magento/Framework/App/State/ReloadProcessorComposite.php](lib/internal/Magento/Framework/App/State/ReloadProcessorComposite.php)
- [lib/internal/Magento/Framework/App/State/ReloadProcessorInterface.php](lib/internal/Magento/Framework/App/State/ReloadProcessorInterface.php)
- [lib/internal/Magento/Framework/Cache/LockGuardedCacheLoader.php](lib/internal/Magento/Framework/Cache/LockGuardedCacheLoader.php)
- [lib/internal/Magento/Framework/Cache/Test/Unit/LockGuardedCacheLoaderTest.php](lib/internal/Magento/Framework/Cache/Test/Unit/LockGuardedCacheLoaderTest.php)
- [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php](lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php)
- [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php](lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php)
- [lib/internal/Magento/Framework/DB/Charset/DefaultCharsetCollationMap.php](lib/internal/Magento/Framework/DB/Charset/DefaultCharsetCollationMap.php)
- [lib/internal/Magento/Framework/DB/Helper/InitStatementsCleanup.php](lib/internal/Magento/Framework/DB/Helper/InitStatementsCleanup.php)
- [lib/internal/Magento/Framework/DB/Test/Unit/Adapter/SqlVersionProviderTest.php](lib/internal/Magento/Framework/DB/Test/Unit/Adapter/SqlVersionProviderTest.php)
- [lib/internal/Magento/Framework/Lock/Backend/Cache.php](lib/internal/Magento/Framework/Lock/Backend/Cache.php)
- [lib/internal/Magento/Framework/Lock/Backend/Database.php](lib/internal/Magento/Framework/Lock/Backend/Database.php)
- [lib/internal/Magento/Framework/Lock/LockManagerInterface.php](lib/internal/Magento/Framework/Lock/LockManagerInterface.php)
- [lib/internal/Magento/Framework/Lock/README.md](lib/internal/Magento/Framework/Lock/README.md)
- [lib/internal/Magento/Framework/Lock/Test/Unit/Backend/CacheTest.php](lib/internal/Magento/Framework/Lock/Test/Unit/Backend/CacheTest.php)
- [lib/internal/Magento/Framework/Lock/Test/Unit/Backend/DatabaseTest.php](lib/internal/Magento/Framework/Lock/Test/Unit/Backend/DatabaseTest.php)
- [lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/DbSchemaWriter.php](lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/DbSchemaWriter.php)
- [lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/Definition/Columns/StringBinary.php](lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/Definition/Columns/StringBinary.php)
- [lib/internal/Magento/Framework/Setup/Declaration/Schema/Dto/Factories/Table.php](lib/internal/Magento/Framework/Setup/Declaration/Schema/Dto/Factories/Table.php)
- [lib/internal/Magento/Framework/Setup/Test/Unit/Declaration/Schema/Db/DbSchemaWriterTest.php](lib/internal/Magento/Framework/Setup/Test/Unit/Declaration/Schema/Db/DbSchemaWriterTest.php)
- [lib/internal/Magento/Framework/Test/Unit/DB/Adapter/SqlVersionProviderTest.php](lib/internal/Magento/Framework/Test/Unit/DB/Adapter/SqlVersionProviderTest.php)
- [setup/src/Magento/Setup/Model/DbInitStatementsCleanup.php](setup/src/Magento/Setup/Model/DbInitStatementsCleanup.php)
- [setup/src/Magento/Setup/Model/Installer.php](setup/src/Magento/Setup/Model/Installer.php)
- [setup/src/Magento/Setup/Test/Unit/Model/InstallerTest.php](setup/src/Magento/Setup/Test/Unit/Model/InstallerTest.php)

</details>



This document covers the foundational infrastructure systems that support Magento 2's installation, database schema management, and deployment. It explains how Magento installs itself, manages database schemas declaratively, handles MySQL/MariaDB version differences, and ensures proper character encoding across database versions.

For information about module system and dependency injection, see [Architecture Fundamentals: Module System and Composer](#1.1). For message queue and asynchronous operations infrastructure, see [Message Queue and Asynchronous Operations](#5.2). For database schema declaration and upgrades during module lifecycle, see [Installation and Database Schema Management](#5.1).

---

## Installation Process Overview

The installation process is orchestrated by `Magento\Setup\Model\Installer`, which executes a series of sequential steps to set up the Magento application. Each step is validated before proceeding to ensure system integrity.

```mermaid
graph TD
    Start["Install Command<br/>bin/magento setup:install"] --> CheckPerms["checkInstallationFilePermissions()"]
    CheckPerms --> CheckExt["checkExtensions()"]
    CheckExt --> Maintenance["setMaintenanceMode(1)"]
    Maintenance --> DeployConfig["installDeploymentConfig()"]
    DeployConfig --> CleanupDB["cleanupDb()<br/>(if --cleanup-db flag)"]
    CleanupDB --> InstallSchema["installSchema()"]
    InstallSchema --> SearchConfig["installSearchConfiguration()"]
    SearchConfig --> UserConfig["installUserConfig()"]
    UserConfig --> EnableCache["enableCaches()"]
    EnableCache --> DataFixtures["installDataFixtures()"]
    DataFixtures --> OrderPrefix["installOrderIncrementPrefix()<br/>(if configured)"]
    OrderPrefix --> AdminUser["installAdminUser()<br/>(if credentials provided)"]
    AdminUser --> CleanCache["cleanCaches()"]
    CleanCache --> MaintenanceOff["setMaintenanceMode(0)"]
    MaintenanceOff --> WriteDate["writeInstallationDate()"]
    WriteDate --> Reindex["reindexAll()"]
    Reindex --> Complete["Installation Complete"]
```

**Sources:** [setup/src/Magento/Setup/Model/Installer.php:369-441]()

### Installation Steps

The `Installer::install()` method defines a `$script` array containing tuples of `[message, method, params]` that execute sequentially:

| Step | Method | Purpose |
|------|--------|---------|
| 1 | `checkInstallationFilePermissions()` | Validates write permissions for required directories |
| 2 | `checkExtensions()` | Verifies required PHP extensions are installed |
| 3 | `setMaintenanceMode(1)` | Enables maintenance mode |
| 4 | `installDeploymentConfig()` | Creates `app/etc/env.php` and `app/etc/config.php` |
| 5 | `cleanupDb()` | Drops all tables if `--cleanup-db` flag is set |
| 6 | `installSchema()` | Creates database tables using declarative schema |
| 7 | `installSearchConfiguration()` | Configures Elasticsearch/OpenSearch |
| 8 | `installUserConfig()` | Sets up store configuration |
| 9 | `enableCaches()` | Enables cache types |
| 10 | `installDataFixtures()` | Applies data patches for all modules |
| 11 | `installOrderIncrementPrefix()` | Sets order increment prefix (optional) |
| 12 | `installAdminUser()` | Creates admin account (if credentials provided) |
| 13 | `cleanCaches()` | Clears all caches |
| 14 | `setMaintenanceMode(0)` | Disables maintenance mode |
| 15 | `writeInstallationDate()` | Records installation timestamp |
| 16 | `reindexAll()` | Triggers all indexers |

**Sources:** [setup/src/Magento/Setup/Model/Installer.php:369-441]()

### Module Configuration

During installation, modules are enabled or disabled based on configuration:

```mermaid
graph LR
    ModuleLoader["ModuleLoader::load()"] --> AllModules["All Available Modules"]
    AllModules --> ReadConfig["Read Current Config<br/>ConfigOptionsListConstants::KEY_MODULES"]
    ReadConfig --> CheckFlags["Check --enable-modules<br/>and --disable-modules"]
    CheckFlags --> BuildResult["Build Result Array<br/>module => 0|1"]
    BuildResult --> SaveConfig["Save to<br/>app/etc/config.php"]
```

The `createModulesConfig()` method processes module enable/disable flags:

- Reads all available modules via `ModuleLoader::load()` [setup/src/Magento/Setup/Model/Installer.php:488-488]()
- Checks existing module states from deployment config [setup/src/Magento/Setup/Model/Installer.php:490-492]()
- Applies `--enable-modules` and `--disable-modules` flags [setup/src/Magento/Setup/Model/Installer.php:495-502]()
- Writes final configuration to `app/etc/config.php` [setup/src/Magento/Setup/Model/Installer.php:507-507]()

**Sources:** [setup/src/Magento/Setup/Model/Installer.php:484-510]()

---

## Database Adapter and MySQL Connection Management

Magento uses `Magento\Framework\DB\Adapter\Pdo\Mysql` as its primary database adapter, which extends Zend Framework's MySQL adapter with Magento-specific functionality.

### Connection Lifecycle

```mermaid
graph TD
    Connect["_connect()"] --> CheckProcess["avoidReusingParentProcessConnection()"]
    CheckProcess --> HasConn{"Connection<br/>Exists?"}
    HasConn -->|Yes| Return["Return Existing"]
    HasConn -->|No| CheckExt{"pdo_mysql<br/>Extension?"}
    CheckExt -->|No| ThrowError["Throw Exception"]
    CheckExt -->|Yes| ParseHost["Parse Host Configuration<br/>(Unix socket or host:port)"]
    ParseHost --> SetOptions["Set PDO Options<br/>MULTI_STATEMENTS=false<br/>STRINGIFY_FETCHES=true"]
    SetOptions --> CreatePDO["Create PDO Connection"]
    CreatePDO --> SetSQLMode["SET SQL_MODE=''"]
    SetSQLMode --> SetTimezone["SET time_zone = '+00:00'"]
    SetTimezone --> InitStatements["Execute initStatements<br/>(if configured)"]
    InitStatements --> SetFlags["Set Connection Flags<br/>EMULATE_PREPARES=true<br/>USE_BUFFERED_QUERY=true"]
    SetFlags --> Return
```

**Key Connection Features:**

1. **Process Fork Detection**: The adapter stores the process ID (`pid`) and detects when a connection is used in a forked child process. If detected, it hides the parent's connection and creates a new one to prevent connection reuse issues. [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php:447-455]()
2. **Automatic Reconnection**: If a connection error occurs (MySQL gone away, lost connection), the adapter automatically attempts to reconnect up to `MAX_CONNECTION_RETRIES` (10) times. [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php:79-79]()
3. **Transaction Management**: Nested transaction support with internal transaction level counter (`_transactionLevel`) and rollback state tracking (`_isRolledBack`). [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php:119-126]()

**Sources:** [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php:79-126](), [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php:447-537]()

---

## Database Version Detection and Management

Magento supports multiple database engines and versions with version-specific handling through `SqlVersionProvider`.

### Supported Database Versions

```mermaid
graph TD
    Start["SqlVersionProvider::getSqlVersion()"] --> Fetch["Fetch SHOW VARIABLES<br/>LIKE 'version'"]
    Fetch --> Match["Match Against<br/>supportedVersionPatterns"]
    Match --> MySQL57{"MySQL 5.7?"}
    Match --> MySQL80{"MySQL 8.0?"}
    Match --> MySQL84{"MySQL 8.4?"}
    Match --> Maria104{"MariaDB 10.4?"}
    Match --> Maria106{"MariaDB 10.6?"}
    Match --> Maria1011{"MariaDB 10.11?"}
    Match --> Maria114{"MariaDB 11.4?"}
    
    MySQL57 -->|5.7.x| Return57["Return '5.7.'"]
    MySQL80 -->|8.0.x| Return80["Return '8.0.'"]
    MySQL84 -->|8.4.x| Return84["Return '8.4.'"]
    Maria104 -->|10.4.x-MariaDB| Return104["Return '10.4.'"]
    Maria106 -->|10.6.x-MariaDB| Return106["Return '10.6.'"]
    Maria1011 -->|10.11.x-MariaDB| Return1011["Return '10.11.'"]
    Maria114 -->|11.4.x-MariaDB| Return114["Return '11.4.'"]
    
    Match --> Unsupported{"No Match?"}
    Unsupported -->|Yes| ThrowException["Throw ConnectionException:<br/>'Current version of RDBMS<br/>is not supported'"]
```

**Version Constants:**

| Constant | Value | Use Case |
|----------|-------|----------|
| `MYSQL_5_7_VERSION` | `'5.7.'` | MySQL 5.7.x series [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:24-24]() |
| `MYSQL_8_0_VERSION` | `'8.0.'` | MySQL 8.0.x series (< 8.0.29) [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:22-22]() |
| `MYSQL_8_0_29_VERSION` | `'8.0.29'` | MySQL 8.0.29+ (utf8mb4 by default) [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:38-38]() |
| `MYSQL_8_4_VERSION` | `'8.4.'` | MySQL 8.4.x series [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:44-44]() |
| `MARIA_DB_10_4_VERSION` | `'10.4.'` | MariaDB 10.4.x series [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:32-32]() |
| `MARIA_DB_10_6_VERSION` | `'10.6.'` | MariaDB 10.6.x series [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:34-34]() |
| `MARIA_DB_10_11_VERSION` | `'10.11.'` | MariaDB 10.11.x series [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:36-36]() |
| `MARIA_DB_11_4_VERSION` | `'11.4.'` | MariaDB 11.4.x series [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:46-46]() |

**Sources:** [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:19-53](), [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:97-130]()

### Version-Specific Behavior Detection

The `SqlVersionProvider` offers methods to detect specific engine capabilities:
- **`isMysqlGte8029()`**: Checks if the engine is MySQL and version is at least 8.0.29. [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:153-161]()
- **`isMariaDbEngine()`**: Detects if the database engine is MariaDB. [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:200-209]()
- **`getMariaDbSuffixKey()`**: Returns the appropriate version suffix for MariaDB installations (e.g., 10.4.27, 10.6.11). [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:169-192]()

**Sources:** [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:153-209]()

---

## Declarative Schema System

Magento 2's declarative schema system allows developers to define database structure in XML files (`db_schema.xml`) rather than writing imperative installation/upgrade scripts.

### DDL Statement Generation

The `DbSchemaWriter` class generates DDL (Data Definition Language) statements from declarative schema definitions:

```mermaid
graph TD
    Schema["db_schema.xml<br/>Table Definition"] --> Create["DbSchemaWriter"]
    Create --> CreateTable["createTable()"]
    CreateTable --> CharsetCheck{"Textual Column<br/>Type?"}
    CharsetCheck -->|Yes| AddCharset["setDefaultCharsetAndCollation()"]
    CharsetCheck -->|No| BuildSQL["Build CREATE TABLE SQL"]
    AddCharset --> BuildSQL
    BuildSQL --> AddConstraints["Add Constraints<br/>(PRIMARY, UNIQUE, FOREIGN)"]
    AddConstraints --> AddIndexes["Add Indexes"]
    AddIndexes --> AddTableOptions["Add Table Options<br/>(ENGINE, CHARSET, COLLATION)"]
    AddTableOptions --> Factory["StatementFactory::create()"]
    Factory --> Statement["Statement Object"]
```

**Sources:** [lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/DbSchemaWriter.php:109-136]()

---

## Character Set and Collation Management

Magento 2 has evolved from `utf8` (3-byte) to `utf8mb4` (4-byte) character set to support full Unicode.

### Version-Specific Defaults

The `Magento\Framework\Setup\Declaration\Schema\Dto\Factories\Table` class handles version-specific defaults:
- **`getDefaultCharset()`**: Uses `SqlVersionProvider` to determine if `utf8mb4` should be the default (e.g., MySQL 8.0.29+). [lib/internal/Magento/Framework/Setup/Declaration/Schema/Dto/Factories/Table.php:106-111]()
- **`getDefaultCollation()`**: Determines the default collation (e.g., `utf8mb4_general_ci`). [lib/internal/Magento/Framework/Setup/Declaration/Schema/Dto/Factories/Table.php:116-121]()

**Sources:** [lib/internal/Magento/Framework/Setup/Declaration/Schema/Dto/Factories/Table.php:101-136]()

---

## System Configuration and Caching

Magento uses a sophisticated system configuration management layer that supports multi-scope (Global, Website, Store) settings and optimized caching.

### Configuration Caching and Locking

The `Magento\Config\App\Config\Type\System` class manages the retrieval and caching of system settings. To handle high-concurrency environments, it uses a `LockGuardedCacheLoader`.

```mermaid
graph TD
    Get["System::get(path)"] --> LoadData["readData()"]
    LoadData --> LockedLoad["LockGuardedCacheLoader::lockedLoadData()"]
    LockedLoad --> OptimisticRead["dataLoader()<br/>(Try cache)"]
    OptimisticRead -->|Found| Return["Return Data"]
    OptimisticRead -->|Missing| AcquireLock["locker->lock(SYSTEM_CONFIG)"]
    AcquireLock -->|Success| Collector["dataCollector()<br/>(Read from DB/Files)"]
    Collector --> Saver["dataSaver()<br/>(Save to Cache)"]
    Saver --> Unlock["locker->unlock()"]
    AcquireLock -->|Failed & Parallel Allowed| Collector
    AcquireLock -->|Failed & Parallel Blocked| Wait["usleep() and Retry"]
```

**Key Components:**
- **`System`**: The primary entry point for system configuration, handling scope inheritance and cache tags. [app/code/Magento/Config/App/Config/Type/System.php:36-46]()
- **`LockGuardedCacheLoader`**: Prevents "cache stampedes" by ensuring only one process regenerates the configuration cache at a time. [lib/internal/Magento/Framework/Cache/LockGuardedCacheLoader.php:110-148]()
- **`Database` Lock Manager**: Implements locking using MySQL's `GET_LOCK()` and `RELEASE_LOCK()`. [lib/internal/Magento/Framework/Lock/Backend/Database.php:75-92]()

**Sources:** [app/code/Magento/Config/App/Config/Type/System.php:183-226](), [lib/internal/Magento/Framework/Cache/LockGuardedCacheLoader.php:110-148](), [lib/internal/Magento/Framework/Lock/Backend/Database.php:75-140]()

---

## Infrastructure Child Pages

For detailed documentation on specific infrastructure components, refer to the following pages:

- **[Installation and Database Schema Management](#5.1)**: Details on the declarative schema system, MySQL adapter, and schema patches.
- **[Message Queue and Asynchronous Operations](#5.2)**: Documentation on AMQP/MySQL-MQ, bulk operations, and async REST endpoints.
- **[Search, Indexing, and Caching](#5.3)**: Coverage of Elasticsearch/OpenSearch, Mview indexing, and Varnish/Redis caching.
- **[Shipping Carriers and Payment Integrations](#5.4)**: Details on carrier frameworks (UPS, FedEx) and PayPal integrations.

---

