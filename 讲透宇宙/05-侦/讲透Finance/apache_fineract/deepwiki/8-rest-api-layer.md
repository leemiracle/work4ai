<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 8 REST API Layer · fetched 2026-11-12 -->

# REST API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fineract-client/src/main/java/org/apache/fineract/client/services/InternalWorkingCapitalLoansApi.java](fineract-client/src/main/java/org/apache/fineract/client/services/InternalWorkingCapitalLoansApi.java)
- [fineract-client/src/main/java/org/apache/fineract/client/util/FineractClient.java](fineract-client/src/main/java/org/apache/fineract/client/util/FineractClient.java)
- [fineract-client/src/main/java/org/apache/fineract/client/util/JSON.java](fineract-client/src/main/java/org/apache/fineract/client/util/JSON.java)
- [fineract-client/src/test/java/org/apache/fineract/client/test/FineractClientApiTests.java](fineract-client/src/test/java/org/apache/fineract/client/test/FineractClientApiTests.java)
- [fineract-core/src/main/java/org/apache/fineract/batch/service/BatchApiServiceImpl.java](fineract-core/src/main/java/org/apache/fineract/batch/service/BatchApiServiceImpl.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java](fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/domain/CommandProcessingResultType.java](fineract-core/src/main/java/org/apache/fineract/commands/domain/CommandProcessingResultType.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/service/CommandSourceService.java](fineract-core/src/main/java/org/apache/fineract/commands/service/CommandSourceService.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java](fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/config/FineractProperties.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/config/FineractProperties.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/domain/BatchRequestContextHolder.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/domain/BatchRequestContextHolder.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/filters/IdempotencyStoreHelper.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/filters/IdempotencyStoreHelper.java)
- [fineract-core/src/test/java/org/apache/fineract/batch/service/BatchApiServiceImplTest.java](fineract-core/src/test/java/org/apache/fineract/batch/service/BatchApiServiceImplTest.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedularWritePlatformServiceJpaRepositoryImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedularWritePlatformServiceJpaRepositoryImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedulerVetoer.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/SchedulerVetoer.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/config/AuthorizationServerConfig.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/config/AuthorizationServerConfig.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProvider.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProvider.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/api/EntityFieldConfigurationApiResource.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/api/EntityFieldConfigurationApiResource.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/data/ClientAddressData.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/data/ClientAddressData.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/data/FieldConfigurationData.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/data/FieldConfigurationData.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/domain/Address.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/domain/Address.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/domain/FieldConfiguration.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/domain/FieldConfiguration.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/serialization/AddressCommandFromApiJsonDeserializer.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/serialization/AddressCommandFromApiJsonDeserializer.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/service/FieldConfigurationReadPlatformService.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/service/FieldConfigurationReadPlatformService.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/service/FieldConfigurationReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/address/service/FieldConfigurationReadPlatformServiceImpl.java)
- [fineract-provider/src/main/resources/application.properties](fineract-provider/src/main/resources/application.properties)
- [fineract-provider/src/test/java/org/apache/fineract/commands/service/CommandSourceServiceTest.java](fineract-provider/src/test/java/org/apache/fineract/commands/service/CommandSourceServiceTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/commands/service/SynchronousCommandProcessingServiceTest.java](fineract-provider/src/test/java/org/apache/fineract/commands/service/SynchronousCommandProcessingServiceTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProviderTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/security/service/TemporaryPasswordAwareAuthenticationProviderTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/notification/eventandlistener/SpringNotificationEventPublisherTest.java](fineract-provider/src/test/java/org/apache/fineract/notification/eventandlistener/SpringNotificationEventPublisherTest.java)
- [fineract-provider/src/test/resources/application-test.properties](fineract-provider/src/test/resources/application-test.properties)

</details>



## Purpose and Scope

The REST API Layer provides the HTTP/JSON interface for all client interactions with Apache Fineract. This layer exposes RESTful endpoints for loan management, savings accounts, client operations, and other core banking functions. This document covers the architectural patterns, resource classes, request processing flow, and integration with the service layer.

For information about the underlying business logic and domain models, see [Loan Management System](#4). For details on authentication and multi-tenancy, see [Multi-Tenancy and Security](#3.1). For data persistence and schema management, see [Database Schema and Migrations](#3.3).

## Architectural Overview

The REST API Layer follows a layered architecture with clear separation between API resources, command processing, and business services:

```mermaid
graph TB
    Client["HTTP Client<br/>(Mobile/Web App)"]
    
    subgraph "REST API Layer - fineract-provider"
        LoansApi["LoansApiResource<br/>@Path('/v1/loans')<br/>GET, POST, PUT, DELETE"]
        TransactionsApi["LoanTransactionsApiResource<br/>@Path('/v1/loans/{id}/transactions')<br/>GET, POST"]
        OtherApis["Other API Resources<br/>(Savings, Clients, etc.)"]
        
        Serializer["DefaultToApiJsonSerializer<br/>JSON Response Serialization"]
        ParamHelper["ApiRequestParameterHelper<br/>Query Parameter Processing"]
        Security["PlatformSecurityContext<br/>Authentication & Authorization"]
    end
    
    subgraph "Command Processing Layer"
        CommandBuilder["CommandWrapperBuilder<br/>Command Construction"]
        CommandService["SynchronousCommandProcessingService<br/>Command Execution & Auditing"]
        RetryConfig["RetryConfigurationAssembler<br/>Resilience4j Configuration"]
    end
    
    subgraph "Service Layer"
        ReadServices["Read Services<br/>LoanReadPlatformService<br/>JDBC + Custom RowMappers"]
        WriteServices["Write Services<br/>LoanWritePlatformService<br/>JPA + Domain Logic"]
    end
    
    subgraph "Domain Layer"
        DomainModels["Domain Models<br/>Loan, LoanTransaction<br/>Business Rules"]
    end
    
    subgraph "Data Layer"
        DB[("Tenant Database<br/>Multi-tenant Isolation")]
    end
    
    Client -->|"HTTP/JSON Request<br/>+ Tenant Header"| LoansApi
    Client --> TransactionsApi
    Client --> OtherApis
    
    LoansApi --> Security
    LoansApi --> ParamHelper
    
    LoansApi -->|"Read Operations"| ReadServices
    LoansApi -->|"Write Operations"| CommandBuilder
    
    TransactionsApi --> Security
    TransactionsApi -->|"Read"| ReadServices
    TransactionsApi -->|"Write"| CommandBuilder
    
    CommandBuilder --> CommandService
    CommandService --> RetryConfig
    CommandService --> WriteServices
    
    ReadServices --> Serializer
    WriteServices --> Serializer
    
    Serializer -->|"JSON Response"| Client
    
    ReadServices --> DB
    WriteServices --> DomainModels
    DomainModels --> DB
    
    style LoansApi fill:#fff9c4
    style TransactionsApi fill:#fff9c4
    style CommandService fill:#ffebee
    style ReadServices fill:#e1f5ff
    style WriteServices fill:#e1f5ff
```

**Sources:** [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:69-85](), [fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java:33-41]()

## API Resource Classes

The REST API is organized into resource classes annotated with JAX-RS annotations. Each resource class maps to a specific domain entity or functional area.

### Loan API Resource

The `LoansApiResource` class is the primary REST endpoint for loan operations:

| HTTP Method | Path Pattern | Purpose | Key Method |
|-------------|--------------|---------|------------|
| GET | `/v1/loans` | List all loans with filtering | `retrieveAll()` |
| GET | `/v1/loans/{loanId}` | Retrieve single loan details | `retrieveLoan()` |
| GET | `/v1/loans/template` | Get template for loan creation | `template()` |
| POST | `/v1/loans` | Create new loan application | `calculateLoanScheduleOrSubmitLoanApplication()` |
| PUT | `/v1/loans/{loanId}` | Update loan application | `modifyLoanApplication()` |
| POST | `/v1/loans/{loanId}?command={action}` | Execute loan action (approve, disburse, etc.) | `stateTransitions()` |
| DELETE | `/v1/loans/{loanId}` | Delete loan application | `deleteLoanApplication()` |

For details on core resources and client management, see [Core API Resources and Client Management](#8.1).

### Loan Transactions API Resource

The `LoanTransactionsApiResource` handles loan transaction operations, including repayments, waivers, and adjustments.

| HTTP Method | Path Pattern | Purpose | Key Method |
|-------------|--------------|---------|------------|
| GET | `/v1/loans/{loanId}/transactions` | List loan transactions | `retrieveAllTransactionsByLoanId()` |
| GET | `/v1/loans/{loanId}/transactions/{transactionId}` | Get single transaction | `retrieveTransaction()` |
| POST | `/v1/loans/{loanId}/transactions?command={type}` | Create transaction (repayment, waiver, etc.) | `executeLoanTransaction()` |

## Request Processing Flow

The REST API processes requests through a consistent flow that separates read and write operations. A critical feature of the modern Fineract API is the inclusion of **Idempotency** and **Retry** mechanisms.

```mermaid
sequenceDiagram
    participant Client
    participant LoansApiResource
    participant Security as PlatformSecurityContext
    participant CommandService as SynchronousCommandProcessingService
    participant Retry as RetryConfigurationAssembler
    participant WriteService as LoanWritePlatformService
    participant CommandSource as CommandSourceService
    
    Client->>LoansApiResource: POST /v1/loans/{id}?command=approve
    LoansApiResource->>Security: authenticatedUser()
    
    LoansApiResource->>CommandService: executeCommand(wrapper, command, ...)
    CommandService->>Retry: getRetryConfigurationForExecuteCommand()
    
    loop Retry Attempt
        CommandService->>CommandSource: saveInitial(wrapper, json, user, idempotencyKey)
        Note right of CommandSource: Persists to m_portfolio_command_source
        CommandService->>WriteService: approveLoanApplication(command)
        WriteService-->>CommandService: CommandProcessingResult
        CommandService->>CommandSource: saveResult(commandSourceId, statusCode, body)
    end
    
    CommandService-->>LoansApiResource: CommandProcessingResult
    LoansApiResource-->>Client: JSON Response
```

**Sources:** [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:106-140](), [fineract-core/src/main/java/org/apache/fineract/commands/service/CommandSourceService.java:66-77](), [fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java:55-68]()

### Key Processing Components

1.  **Security Context** (`PlatformSecurityContext`): Authenticates requests and validates permissions.
2.  **Command Processing Service** (`SynchronousCommandProcessingService`): Orchestrates command execution, handling retries via Resilience4j and idempotency checks [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:69-85]().
3.  **Retry Configuration** (`RetryConfigurationAssembler`): Assembles `Retry` instances based on `FineractProperties` (e.g., `fineract.retry.instances.executeCommand.maxAttempts`) [fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java:55-68]().
4.  **Idempotency Handling**: Uses `IdempotencyKeyResolver` and `CommandSourceService` to ensure the same request is not processed twice if an `Idempotency-Key` header is provided [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:123-133]().

**Sources:** [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/config/FineractProperties.java:94](), [fineract-provider/src/main/resources/application.properties:94]()

## Batch API

Fineract supports a Batch API that allows multiple requests to be grouped into a single HTTP call.

*   **Enclosing Transactions**: Batch requests can be executed with or without an enclosing transaction via `BatchApiServiceImpl` [fineract-core/src/main/java/org/apache/fineract/batch/service/BatchApiServiceImpl.java:108-122]().
*   **Retry for Batch**: The `RetryConfigurationAssembler` provides specific configurations for batch retries to handle optimistic locking failures across multiple batch items [fineract-core/src/main/java/org/apache/fineract/commands/configuration/RetryConfigurationAssembler.java:70-88]().

**Sources:** [fineract-core/src/main/java/org/apache/fineract/batch/service/BatchApiServiceImpl.java:144-165]()

## API Client SDK and Feign Client

Fineract provides a generated Java SDK (`fineract-client`) and a Feign-based client for simplified integration.

*   **fineract-client SDK**: A type-safe Java client generated from the OpenAPI specification. It includes service interfaces like `LoansApi`, `SavingsAccountsApi`, and `ClientApi` [fineract-client/src/main/java/org/apache/fineract/client/util/FineractClient.java:53-104]().
*   **FineractClient Utility**: A helper class to initialize the SDK with Basic Auth or OAuth2 credentials using OkHttp [fineract-client/src/main/java/org/apache/fineract/client/util/FineractClient.java:32-37]().

For details on the SDK and Feign client implementation, see [API Client SDK and Feign Client](#8.2).

**Sources:** [fineract-client/src/main/java/org/apache/fineract/client/util/FineractClient.java:1-128]()

## API Documentation (Swagger/OpenAPI)

The REST API is comprehensively documented using Swagger/OpenAPI annotations.

*   **Annotations**: API methods are annotated with JAX-RS and Swagger annotations to describe endpoints, parameters, and status codes.
*   **SDK Generation**: The OpenAPI spec is used to generate the `fineract-client` module (Java and TypeScript) during the build process.

## Service Layer Integration

The REST API integrates with the service layer through dependency injection of platform services.

### Read Service Integration
Read operations use dedicated read services (e.g., `LoanReadPlatformService`) that execute optimized JDBC queries.

### Write Service Integration
Write operations route through the `SynchronousCommandProcessingService` to write platform services. These services handle domain logic, state machine transitions, and persistence via JPA repositories.

**Sources:** [fineract-core/src/main/java/org/apache/fineract/commands/service/SynchronousCommandProcessingService.java:81-83]()

## API Versioning

Fineract uses URL-based versioning with all endpoints under the `/v1` prefix.

*   **Security Configuration**: The `SecurityConfig` class secures all paths under `/api/**` and enforces tenant-aware authentication [fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java:124]().

**Sources:** [fineract-provider/src/main/java/org/apache/fineract/infrastructure/core/config/SecurityConfig.java:124]()

---

