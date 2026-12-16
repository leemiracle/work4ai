<!-- source: DeepWiki mcp.deepwiki.com · repo magento/magento2 · page 7 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/code/Magento/Sales/Controller/Adminhtml/Order/Create/ConfigureProductToAdd.php](app/code/Magento/Sales/Controller/Adminhtml/Order/Create/ConfigureProductToAdd.php)
- [app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Create/ConfigureProductToAddTest.php](app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Create/ConfigureProductToAddTest.php)
- [app/code/Magento/SalesRule/Model/ResourceModel/Rule/DateApplier.php](app/code/Magento/SalesRule/Model/ResourceModel/Rule/DateApplier.php)
- [dev/tests/api-functional/phpunit_graphql.xml.dist](dev/tests/api-functional/phpunit_graphql.xml.dist)
- [dev/tests/api-functional/phpunit_rest.xml.dist](dev/tests/api-functional/phpunit_rest.xml.dist)
- [dev/tests/api-functional/phpunit_soap.xml.dist](dev/tests/api-functional/phpunit_soap.xml.dist)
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
- [dev/tests/integration/framework/tests/unit/phpunit.xml.dist](dev/tests/integration/framework/tests/unit/phpunit.xml.dist)
- [dev/tests/integration/phpunit.xml.dist](dev/tests/integration/phpunit.xml.dist)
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
- [dev/tests/setup-integration/framework/tests/unit/phpunit.xml.dist](dev/tests/setup-integration/framework/tests/unit/phpunit.xml.dist)
- [dev/tests/setup-integration/phpunit.xml.dist](dev/tests/setup-integration/phpunit.xml.dist)
- [dev/tests/static/framework/tests/unit/phpunit.xml.dist](dev/tests/static/framework/tests/unit/phpunit.xml.dist)
- [dev/tests/static/phpunit-all.xml.dist](dev/tests/static/phpunit-all.xml.dist)
- [dev/tests/static/phpunit.xml.dist](dev/tests/static/phpunit.xml.dist)
- [dev/tests/unit/phpunit.xml.dist](dev/tests/unit/phpunit.xml.dist)
- [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php](lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php)
- [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php](lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php)
- [lib/internal/Magento/Framework/DB/Charset/DefaultCharsetCollationMap.php](lib/internal/Magento/Framework/DB/Charset/DefaultCharsetCollationMap.php)
- [lib/internal/Magento/Framework/DB/Helper/InitStatementsCleanup.php](lib/internal/Magento/Framework/DB/Helper/InitStatementsCleanup.php)
- [lib/internal/Magento/Framework/DB/Test/Unit/Adapter/SqlVersionProviderTest.php](lib/internal/Magento/Framework/DB/Test/Unit/Adapter/SqlVersionProviderTest.php)
- [lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/DbSchemaWriter.php](lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/DbSchemaWriter.php)
- [lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/Definition/Columns/StringBinary.php](lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/Definition/Columns/StringBinary.php)
- [lib/internal/Magento/Framework/Setup/Declaration/Schema/Dto/Factories/Table.php](lib/internal/Magento/Framework/Setup/Declaration/Schema/Dto/Factories/Table.php)
- [lib/internal/Magento/Framework/Setup/Test/Unit/Declaration/Schema/Db/DbSchemaWriterTest.php](lib/internal/Magento/Framework/Setup/Test/Unit/Declaration/Schema/Db/DbSchemaWriterTest.php)
- [lib/internal/Magento/Framework/Test/Unit/DB/Adapter/SqlVersionProviderTest.php](lib/internal/Magento/Framework/Test/Unit/DB/Adapter/SqlVersionProviderTest.php)
- [setup/src/Magento/Setup/Model/DbInitStatementsCleanup.php](setup/src/Magento/Setup/Model/DbInitStatementsCleanup.php)
- [setup/src/Magento/Setup/Model/Installer.php](setup/src/Magento/Setup/Model/Installer.php)
- [setup/src/Magento/Setup/Test/Unit/Model/InstallerTest.php](setup/src/Magento/Setup/Test/Unit/Model/InstallerTest.php)

</details>



The Magento 2 testing infrastructure is a multi-layered system designed to ensure the reliability, performance, and integrity of the e-commerce platform across different levels of abstraction. The framework ranges from low-level PHPUnit tests for individual classes to high-level browser-based end-to-end scenarios.

### Testing Strategy Overview

Magento utilizes a "Testing Pyramid" approach, where the volume of tests decreases as the complexity and execution time increase. The infrastructure is divided into several distinct suites, each managed by its own configuration and bootstrap process.

| Test Layer | Framework / Tool | Purpose |
| :--- | :--- | :--- |
| **Unit** | PHPUnit | Validates isolated logic in individual classes without database access. |
| **Integration** | PHPUnit + Magento Framework | Validates interactions between components, including database and DI container. |
| **API-Functional** | REST / GraphQL / SOAP | Validates external API contracts and end-to-end business logic via web services. |
| **Setup-Integration** | Custom Setup Framework | Validates installation, upgrade paths, and declarative schema integrity. |
| **Static Analysis** | PHPUnit + Custom Linters | Ensures code quality, compliance with coding standards, and integrity of XML configs. |
| **MFTF** | Selenium / Codeception | XML-based browser tests for end-to-end storefront and admin scenarios. |

**Sources:**
- [dev/tests/unit/phpunit.xml.dist:27-45]()
- [dev/tests/integration/phpunit.xml.dist:28-38]()
- [dev/tests/api-functional/phpunit_graphql.xml.dist:17-24]()

---

### Unit and Integration Testing

Unit tests in Magento are designed for speed and isolation, excluding the Magento `ObjectManager` to ensure no side effects from the environment [dev/tests/unit/phpunit.xml.dist:14-26](). In contrast, Integration tests utilize a specialized bootstrap that initializes the application environment, including the database and configuration [dev/tests/integration/phpunit.xml.dist:13-14]().

A key feature of the Integration framework is the use of `@magento` annotations in DocBlocks to manage test state, such as `@magentoDataFixture` for populating the database or `@magentoDbIsolation` to wrap tests in transactions.

For more details on fixture management, annotations, and the integration bootstrap, see **[Unit and Integration Test Framework](#7.1)**.

**Sources:**
- [dev/tests/unit/phpunit.xml.dist:1-57]()
- [dev/tests/integration/phpunit.xml.dist:41-81]()
- [dev/tests/integration/framework/Magento/TestFramework/Event/Subscribers.php:1-30]()

---

### API-Functional and Browser Testing

API-Functional tests validate the system from the perspective of an external client. They execute real HTTP requests against a running Magento instance using REST, GraphQL, or SOAP protocols [dev/tests/api-functional/phpunit_rest.xml.dist:35-37]().

The Magento Functional Testing Framework (MFTF) sits at the top of the testing stack. It uses XML to define test steps, data entities, and action groups, which are then compiled into PHP Codeception tests for browser execution.

For details on GraphQL/REST test abstracts and MFTF XML structures, see **[API-Functional and MFTF Tests](#7.2)**.

**Sources:**
- [dev/tests/api-functional/phpunit_graphql.xml.dist:27-55]()
- [dev/tests/api-functional/phpunit_soap.xml.dist:34-41]()

---

### Setup and Upgrade Infrastructure

The Setup-Integration suite specifically targets the installation and upgrade logic. It ensures that the `Magento\Setup\Model\Installer` correctly applies declarative schemas and data patches across different database versions, including MySQL and MariaDB [setup/src/Magento/Setup/Model/Installer.php:72-93]().

The following diagram illustrates how the Setup testing infrastructure bridges natural language requirements for database integrity to the code entities responsible for schema validation.

**Diagram: Setup Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Install Database Schema'"]
        B["'Upgrade Module Version'"]
        C["'Validate DB Version Support'"]
    end

    subgraph "Code Entity Space"
        A --> D["Magento\Setup\Model\Installer::installSchema()"]
        B --> E["Magento\Framework\Setup\Patch\PatchApplier"]
        C --> F["Magento\Framework\DB\Adapter\SqlVersionProvider"]
        
        D --> G["Magento\Framework\Setup\Declaration\Schema\Db\MySQL\DbSchemaWriter"]
        F --> H["MYSQL_8_0_29_VERSION"]
        F --> I["MARIA_DB_10_6_VERSION"]
    end
    
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
    style H font-family:monospace
    style I font-family:monospace
```
**Sources:**
- [setup/src/Magento/Setup/Model/Installer.php:244-256]()
- [lib/internal/Magento/Framework/DB/Adapter/SqlVersionProvider.php:17-53]()
- [lib/internal/Magento/Framework/Setup/Declaration/Schema/Db/MySQL/DbSchemaWriter.php:30-41]()

---

### Test Execution Lifecycle

Magento uses an event-driven subscriber system to manage the lifecycle of tests, particularly for integration and functional suites. This allows the framework to clean up files, reset the `ObjectManager`, or flush caches between test runs [dev/tests/integration/phpunit.xml.dist:87-88]().

**Diagram: Integration Test Execution Flow**
```mermaid
sequenceDiagram
    participant B as "dev/tests/integration/framework/bootstrap.php"
    participant S as "Magento\TestFramework\Event\Subscribers"
    participant T as "TestCase (@magentoDataFixture)"
    participant DB as "Mysql Adapter"

    B->>S: "startTestExecution"
    S->>DB: "TESTS_CLEANUP (DROP/CREATE DB)"
    T->>S: "testPreprationStarted"
    S->>DB: "Apply Fixtures (e.g. tax_rule.php)"
    T->>T: "execute test logic"
    T->>S: "testFinished"
    S->>DB: "Rollback Transaction / Reset State"
```

**Sources:**
- [dev/tests/integration/phpunit.xml.dist:41-54]()
- [dev/tests/integration/framework/Magento/TestFramework/TestCase/SetupTestCase.php:100-110]()
- [lib/internal/Magento/Framework/DB/Adapter/Pdo/Mysql.php:115-126]()

### Static Analysis and Standards
The `dev/tests/static` suite performs non-execution validation, including:
* **PHP Code Sniffer:** Enforces Magento Coding Standards.
* **PHPStan:** Performs static type checking.
* **Integrity Tests:** Validates that `layout.xml`, `webapi.xml`, and `module.xml` files are well-formed and follow XSD schemas.

**Sources:**
- [dev/tests/static/phpunit.xml.dist:1-20]() (Referenced via file cluster)

---

