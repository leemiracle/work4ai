<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fineract-core/src/main/java/org/apache/fineract/batch/service/BatchApiServiceImpl.java](fineract-core/src/main/java/org/apache/fineract/batch/service/BatchApiServiceImpl.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java](fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/domain/CommandProcessingResultType.java](fineract-core/src/main/java/org/apache/fineract/commands/domain/CommandProcessingResultType.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/service/CommandSourceService.java](fineract-core/src/main/java/org/apache/fineract/commands/service/CommandSourceService.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java](fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/configuration/api/GlobalConfigurationConstants.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/configuration/api/GlobalConfigurationConstants.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/configuration/domain/ConfigurationDomainService.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/configuration/domain/ConfigurationDomainService.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/config/FineractProperties.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/config/FineractProperties.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/domain/BatchRequestContextHolder.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/domain/BatchRequestContextHolder.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/filters/IdempotencyStoreHelper.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/filters/IdempotencyStoreHelper.java)
- [fineract-core/src/test/java/org/apache/fineract/batch/service/BatchApiServiceImplTest.java](fineract-core/src/test/java/org/apache/fineract/batch/service/BatchApiServiceImplTest.java)
- [fineract-investor/src/main/java/org/apache/fineract/investor/service/ExternalAssetOwnerTransferOutstandingInterestCalculation.java](fineract-investor/src/main/java/org/apache/fineract/investor/service/ExternalAssetOwnerTransferOutstandingInterestCalculation.java)
- [fineract-investor/src/main/resources/db/changelog/tenant/module/investor/parts/0019_add_configurable_allowed_loan_statuses.xml](fineract-investor/src/main/resources/db/changelog/tenant/module/investor/parts/0019_add_configurable_allowed_loan_statuses.xml)
- [fineract-investor/src/test/java/org/apache/fineract/investor/service/ExternalAssetOwnerTransferOutstandingInterestCalculationTest.java](fineract-investor/src/test/java/org/apache/fineract/investor/service/ExternalAssetOwnerTransferOutstandingInterestCalculationTest.java)
- [fineract-loan-origination/src/main/resources/db/changelog/tenant/module/loanorigination/parts/0004_add_global_config_originator_creation.xml](fineract-loan-origination/src/main/resources/db/changelog/tenant/module/loanorigination/parts/0004_add_global_config_originator_creation.xml)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanTransactionApiConstants.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanTransactionApiConstants.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanTransactionEnumData.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanTransactionEnumData.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/LoanTransactionType.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/LoanTransactionType.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanproduct/service/LoanEnumerations.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanproduct/service/LoanEnumerations.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/api/GlobalConfigurationApiResource.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/api/GlobalConfigurationApiResource.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/domain/ConfigurationDomainServiceJpa.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/domain/ConfigurationDomainServiceJpa.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedularWritePlatformServiceJpaRepositoryImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedularWritePlatformServiceJpaRepositoryImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedulerVetoer.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedulerVetoer.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/config/AuthorizationServerConfig.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/config/AuthorizationServerConfig.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProvider.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProvider.java)
- [fineract-provider/src/main/resources/application.properties](fineract-provider/src/main/resources/application.properties)
- [fineract-provider/src/main/resources/db/changelog/tenant/changelog-tenant.xml](fineract-provider/src/main/resources/db/changelog/tenant/changelog-tenant.xml)
- [fineract-provider/src/main/resources/db/changelog/tenant/parts/0147_enable_payment_hub_integration.xml](fineract-provider/src/main/resources/db/changelog/tenant/parts/0147_enable_payment_hub_integration.xml)
- [fineract-provider/src/test/java/org/apache/fineract/commands/service/CommandSourceServiceTest.java](fineract-provider/src/test/java/org/apache/fineract/commands/service/CommandSourceServiceTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/commands/service/SynchronousCommandProcessingServiceTest.java](fineract-provider/src/test/java/org/apache/fineract/commands/service/SynchronousCommandProcessingServiceTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/event/external/service/ExternalEventConfigurationValidationServiceTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/event/external/service/ExternalEventConfigurationValidationServiceTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProviderTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProviderTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/notification/eventandlistener/SpringNotificationEventPublisherTest.java](fineract-provider/src/test/java/org/apache/fineract/notification/eventandlistener/SpringNotificationEventPublisherTest.java)
- [fineract-provider/src/test/resources/application-test.properties](fineract-provider/src/test/resources/application-test.properties)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/GlobalConfigurationTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/GlobalConfigurationTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanCatchUpIntegrationTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanCatchUpIntegrationTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/common/ExternalEventConfigurationHelper.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/common/ExternalEventConfigurationHelper.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/common/GlobalConfigurationHelper.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/common/GlobalConfigurationHelper.java)

</details>



## Purpose and Scope

This document covers the cross-cutting architectural concerns in Apache Fineract that form the foundation of the system. These concerns include:

- **Multi-tenancy**: How Fineract isolates data and configuration for multiple organizations within a single deployment. For details, see [Multi-Tenancy and Security](#3.1).
- **Security**: Authentication (Basic, OAuth2, OIDC), authorization (RBAC), and the security filter chain. For details, see [Multi-Tenancy and Security](#3.1).
- **Configuration**: Application-level properties and runtime global configurations. For details, see [Application Configuration](#3.2).
- **Database Architecture**: Schema management, Liquibase migrations, and multi-database support. For details, see [Database Schema and Migrations](#3.3).
- **Command Processing**: The CQRS-inspired pattern for handling all state-changing operations, including idempotency and maker-checker. For details, see [Command Processing Pattern](#3.4).

---

## Architectural Layers

Fineract follows a layered architecture where incoming HTTP requests pass through several infrastructure layers before reaching domain services. The diagram below associates system names with code entities to bridge natural language and code.

### Request Processing Pipeline
```mermaid
graph TB
    subgraph "Natural Language: Infrastructure Filters"
        TenantFilter["TenantAwareBasicAuthenticationFilter"]
        CorrelationFilter["CorrelationHeaderFilter"]
        InstanceModeFilter["FineractInstanceModeApiFilter"]
        COBFilter["LoanCOBApiFilter"]
        IdempotencyFilter["IdempotencyStoreFilter"]
        TwoFactorFilter["TwoFactorAuthenticationFilter"]
    end
    
    subgraph "Code Entity Space: Security & Context"
        SecurityConfig["SecurityConfig.java"]
        FineractProperties["FineractProperties.java"]
        ThreadLocalContext["ThreadLocalContextUtil.java"]
        RequestContext["FineractRequestContextHolder.java"]
    end
    
    subgraph "Natural Language: Application Layer"
        CommandService["SynchronousCommandProcessingService"]
        RestResources["REST API Resources<br/>(e.g., LoansApiResource)"]
        BatchService["BatchApiServiceImpl"]
    end

    subgraph "Code Entity Space: Data Access"
        TenantDB[("Tenant Database<br/>(e.g., fineract_default)")]
        SystemDB[("System Database<br/>(fineract_tenants)")]
        CommandSourceRepo["CommandSourceRepository"]
    end
    
    TenantFilter --> CorrelationFilter
    CorrelationFilter --> InstanceModeFilter
    InstanceModeFilter --> COBFilter
    COBFilter --> IdempotencyFilter
    IdempotencyFilter --> TwoFactorFilter
    TwoFactorFilter --> SecurityConfig
    
    SecurityConfig -.->|"Uses"| FineractProperties
    SecurityConfig --> RestResources
    RestResources --> CommandService
    BatchService --> CommandService
    
    CommandService --> ThreadLocalContext
    CommandService --> RequestContext
    CommandService --> CommandSourceRepo
    
    ThreadLocalContext -.->|"Routes to"| TenantDB
    TenantFilter -.->|"Lookup"| SystemDB
```
**Sources**:
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java:31-49]()
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java:122-193]()
- [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:106-135]()

---

## Multi-Tenancy and Security

Fineract implements a **shared-deployment, separate-schema** multi-tenancy model. Isolation is enforced via the `Fineract-Platform-TenantId` header.

- **Isolation**: Each tenant has its own database schema defined in `application.properties` via `fineract.tenant.*` properties [fineract-provider/src/main/resources/application.properties:55-73]().
- **Authentication**: Supports Basic Auth, OAuth2, and OIDC Federation [fineract-provider/src/main/resources/application.properties:24-50]().
- **Authorization**: Role-Based Access Control (RBAC) is integrated into the Spring Security filter chain. The `SecurityConfig` manages permissions like `ALL_FUNCTIONS`, `ALL_FUNCTIONS_READ`, and `ALL_FUNCTIONS_WRITE` [fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java:84-87]().

For details, see [Multi-Tenancy and Security](#3.1).

---

## Application Configuration

Configuration is split between static application properties and dynamic global settings.

- **Static Configuration**: Managed via `FineractProperties`, which maps environment variables to type-safe Java objects [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/config/FineractProperties.java:37-40]().
- **Dynamic Configuration**: Managed via `ConfigurationDomainServiceJpa`. Settings such as Maker-Checker, Amazon S3 enablement, and Holiday-related transaction rules are stored in the database and can be toggled at runtime [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/domain/ConfigurationDomainServiceJpa.java:48-120]().
- **Global Constants**: Key configuration keys are centralized in `GlobalConfigurationConstants` [fineract-core/src/main/java/org/apache/fineract/infrastructure/configuration/api/GlobalConfigurationConstants.java:1-50]().

For details, see [Application Configuration](#3.2).

---

## Database Schema and Migrations

Fineract uses **Liquibase** for version-controlled schema evolution across multiple database types (PostgreSQL, MySQL, MariaDB).

- **Migration Structure**: The `changelog-tenant.xml` serves as the master manifest, including hundreds of specific parts for features like audit entries, Spring Batch structures, and external event tables [fineract-provider/src/main/resources/db/changelog/tenant/changelog-tenant.xml:25-88]().
- **Tenant Upgrades**: Schema updates are applied per-tenant. The system supports specific initialization data for different DB engines, such as `0003_postgresql_specific_initial_data.xml` [fineract-provider/src/main/resources/db/changelog/tenant/changelog-tenant.xml:25-25]().

For details, see [Database Schema and Migrations](#3.3).

---

## Command Processing Pattern

State-changing operations follow a CQRS-inspired command pattern to ensure idempotency, auditability, and maker-checker support.

### Command Execution Workflow
```mermaid
sequenceDiagram
    participant API as REST Resource / Batch
    participant SyncService as SynchronousCommandProcessingService
    participant Resolver as IdempotencyKeyResolver
    participant CS_Service as CommandSourceService
    participant Handler as NewCommandSourceHandler
    
    API->>SyncService: executeCommand(wrapper, jsonCommand)
    SyncService->>Resolver: resolve(wrapper)
    Resolver-->>SyncService: idempotencyKey
    SyncService->>CS_Service: getCommandSource(id)
    alt New Request
        SyncService->>CS_Service: processCommandAndSaveResult(...)
        CS_Service->>Handler: processCommand(command)
        Handler-->>CS_Service: CommandProcessingResult
        CS_Service-->>SyncService: Final Result
    else Duplicate Request
        CS_Service-->>SyncService: Cached CommandSource
        SyncService-->>API: Throw IdempotentException
    end
    SyncService-->>API: Return result
```

- **Idempotency**: The `SynchronousCommandProcessingService` uses an `IdempotencyKeyResolver` to detect duplicate requests and prevent double-processing [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:123-133]().
- **Maker-Checker**: The `ConfigurationDomainService` is queried to check if a specific task permission requires a separate "checker" approval before final execution [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/domain/ConfigurationDomainServiceJpa.java:48-62]().
- **Audit Trail**: Every command execution result (PROCESSED or ERROR) is persisted in the audit trail [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:21-22]().

For details, see [Command Processing Pattern](#3.4).

**Sources**:
- [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:69-140]()
- [fineract-core/src/main/java/org/apache/fineract/batch/service/BatchApiServiceImpl.java:124-133]()
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/domain/ConfigurationDomainServiceJpa.java:41-81]()

---

