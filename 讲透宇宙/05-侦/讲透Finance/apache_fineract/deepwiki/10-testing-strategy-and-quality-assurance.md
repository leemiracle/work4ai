<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 10 Testing Strategy and Quality Assurance · fetched 2026-11-12 -->

# Testing Strategy and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fineract-core/src/main/java/org/apache/fineract/commands/domain/CommandWrapperConstants.java](fineract-core/src/main/java/org/apache/fineract/commands/domain/CommandWrapperConstants.java)
- [fineract-core/src/main/java/org/apache/fineract/commands/service/CommandWrapperBuilder.java](fineract-core/src/main/java/org/apache/fineract/commands/service/CommandWrapperBuilder.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/data/loanproduct/DefaultLoanProduct.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/data/loanproduct/DefaultLoanProduct.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/factory/LoanProductsRequestFactory.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/factory/LoanProductsRequestFactory.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/factory/LoanRequestFactory.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/factory/LoanRequestFactory.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/helper/ErrorMessageHelper.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/helper/ErrorMessageHelper.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/loan/LoanStepDef.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/loan/LoanStepDef.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/loan/WorkingCapitalLoanAccountStepDef.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/loan/WorkingCapitalLoanAccountStepDef.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/support/TestContextKey.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/support/TestContextKey.java)
- [fineract-e2e-tests-runner/src/test/resources/features/WorkingCapitalDiscountAdjustmentBackdateUndo.feature](fineract-e2e-tests-runner/src/test/resources/features/WorkingCapitalDiscountAdjustmentBackdateUndo.feature)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanApiConstants.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanApiConstants.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanTransactionsApiResourceSwagger.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanTransactionsApiResourceSwagger.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanTransactionData.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanTransactionData.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/Loan.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/Loan.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/LoanTransaction.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/LoanTransaction.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/mapper/LoanTransactionMapper.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/mapper/LoanTransactionMapper.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanDownPaymentHandlerServiceImpl.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanDownPaymentHandlerServiceImpl.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanReadPlatformService.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanReadPlatformService.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanTransactionsApiResource.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoanTransactionsApiResource.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoansApiResource.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoansApiResource.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoansApiResourceSwagger.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/api/LoansApiResourceSwagger.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/LoanAccountDomainServiceJpa.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/domain/LoanAccountDomainServiceJpa.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/rescheduleloan/service/LoanRescheduleRequestWritePlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/rescheduleloan/service/LoanRescheduleRequestWritePlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanApplicationWritePlatformServiceJpaRepositoryImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanApplicationWritePlatformServiceJpaRepositoryImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanChargeWritePlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanChargeWritePlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanUtilService.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanUtilService.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanWritePlatformServiceJpaRepositoryImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/service/LoanWritePlatformServiceJpaRepositoryImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/starter/LoanAccountConfiguration.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/loanaccount/starter/LoanAccountConfiguration.java)
- [fineract-provider/src/test/java/org/apache/fineract/portfolio/loanaccount/service/LoanDownPaymentHandlerServiceImplTest.java](fineract-provider/src/test/java/org/apache/fineract/portfolio/loanaccount/service/LoanDownPaymentHandlerServiceImplTest.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/WorkingCapitalLoanConstants.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/WorkingCapitalLoanConstants.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/accounting/WorkingCapitalLoanAccountingProcessor.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/accounting/WorkingCapitalLoanAccountingProcessor.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/api/WorkingCapitalLoanTransactionsApiResource.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/api/WorkingCapitalLoanTransactionsApiResource.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/serialization/WorkingCapitalLoanDataValidator.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/serialization/WorkingCapitalLoanDataValidator.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanAmortizationScheduleWriteService.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanAmortizationScheduleWriteService.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanAmortizationScheduleWriteServiceImpl.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanAmortizationScheduleWriteServiceImpl.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanWritePlatformService.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanWritePlatformService.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanWritePlatformServiceImpl.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/service/WorkingCapitalLoanWritePlatformServiceImpl.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/AdvancedPaymentAllocationLoanRepaymentScheduleTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/AdvancedPaymentAllocationLoanRepaymentScheduleTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/BaseLoanIntegrationTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/BaseLoanIntegrationTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/ClientLoanIntegrationTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/ClientLoanIntegrationTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanTransactionTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanTransactionTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/common/loans/LoanTransactionHelper.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/common/loans/LoanTransactionHelper.java)

</details>



This document provides an overview of the testing strategies and quality assurance practices used in Apache Fineract. It covers automated testing pipelines, code quality tools, testing frameworks, and quality gates that ensure the platform maintains high standards of reliability and functionality.

## Overview

Apache Fineract employs a comprehensive quality assurance strategy with multiple layers of validation to ensure code quality, functionality, and reliability. The QA approach includes:

1.  **Automated CI/CD Pipelines** - Multi-database testing across PostgreSQL, MariaDB, and MySQL.
2.  **Code Quality Analysis** - SonarQube integration for static analysis.
3.  **Multi-layered Testing** - Unit, integration, and end-to-end tests.
4.  **Quality Gates** - Automated checks and standards enforcement.
5.  **Docker-based Testing** - Containerized test environments for consistency.

The platform runs extensive automated tests on every code change, ensuring compatibility across different database systems and maintaining financial calculation accuracy.

Sources:
- [.github/workflows/build-postgresql.yml:1-94]()
- [.github/workflows/build-mariadb.yml:1-93]()
- [.github/workflows/build-mysql.yml:1-93]()
- [.github/workflows/sonarqube.yml:1-38]()

## CI/CD Pipeline and Automated Testing

### Multi-Database Testing Matrix with Test Sharding

Apache Fineract maintains compatibility across multiple database systems through automated testing pipelines that execute the full test suite against each supported database. Tests are parallelized using a **5-shard strategy** for unit and integration tests.

**Database Testing Matrix with Sharding:**
```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        PostgreSQLPipeline["build-postgresql.yml"]
        MariaDBPipeline["build-mariadb.yml"] 
        MySQLPipeline["build-mysql.yml"]
    end
    
    subgraph "Database Services"
        PostgreSQL["PostgreSQL 17.4"]
        MariaDB["MariaDB 11.5.2"]
        MySQL["MySQL 9.1"]
    end
    
    subgraph "Test Sharding (5 Shards)"
        Shard1["test-core-1"]
        Shard2["test-core-2"]
        Shard3["test-core-3"]
        Shard4["test-core-4"]
        Shard5["test-core-5"]
    end
    
    subgraph "Test Execution Per Shard"
        SplitScript["scripts/split-tests.sh"]
        GradleTest["./gradlew MODULE:test --tests CLASS"]
    end
    
    PostgreSQLPipeline --> PostgreSQL
    MariaDBPipeline --> MariaDB
    MySQLPipeline --> MySQL
    
    PostgreSQL --> Shard1
    PostgreSQL --> Shard2
    PostgreSQL --> Shard3
    PostgreSQL --> Shard4
    PostgreSQL --> Shard5
    
    Shard1 --> SplitScript
    SplitScript --> GradleTest
```

Sources:
- [.github/workflows/build-postgresql.yml:8-96]()
- [.github/workflows/build-mariadb.yml:8-95]()
- [.github/workflows/build-mysql.yml:8-95]()

## Integration Tests

The integration testing framework validates APIs, business logic, and cross-component interactions. Integration tests use **REST Assured** for API testing and run against actual database instances.

Key infrastructure includes:
*   `BaseLoanIntegrationTest`: The base class providing common loan setup, including currency and frequency constants [integration-tests/src/test/java/org/apache/fineract/integrationtests/BaseLoanIntegrationTest.java:21-50]().
*   `LoanTransactionHelper`: Simplifies loan operations like disbursement, repayment, and charge-offs [integration-tests/src/test/java/org/apache/fineract/integrationtests/common/loans/LoanTransactionHelper.java:120-130]().
*   `ClientHelper`, `SavingsAccountHelper`, `SchedulerJobHelper`: Domain-specific utilities for managing entity lifecycles during tests.

For details, see [Integration Tests](#10.1).

Sources:
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/BaseLoanIntegrationTest.java:19-122]()
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/common/loans/LoanTransactionHelper.java:116-130]()
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/ClientLoanIntegrationTest.java:127-135]()

## End-to-End (Cucumber) Tests

Apache Fineract uses **Cucumber BDD** for behavior-driven end-to-end testing. These tests bridge natural language business requirements with technical execution.

**BDD to Code Mapping:**
```mermaid
flowchart LR
    subgraph "Natural Language Space (Gherkin)"
        Feature["WorkingCapitalDiscountAdjustment.feature"]
        Scenario["Scenario: Undo discount adjustment"]
        Step["When Admin adjusts discount..."]
    end
    
    subgraph "Code Entity Space (Java/Cucumber)"
        StepDef["LoanStepDef.java"]
        WCStepDef["WorkingCapitalLoanAccountStepDef.java"]
        Runner["Cucumber Runner"]
        Factory["LoanRequestFactory.java"]
        Context["TestContextKey.java"]
    end

    Feature --> Runner
    Scenario --> StepDef
    Step --> WCStepDef
    WCStepDef --> Factory
    StepDef --> Context
```

**Key E2E Components:**
*   **fineract-e2e-tests-core**: Contains step definitions (e.g., `LoanStepDef` [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/loan/LoanStepDef.java:19-65]()) and factories (e.g., `LoanProductsRequestFactory`).
*   **fineract-e2e-tests-runner**: Contains the `.feature` files and global initializers.
*   **TestContextKey**: A central registry for keys used to share state between steps, such as `LOAN_CREATE_RESPONSE` or `WORKING_CAPITAL_LOAN_CREATE_RESPONSE` [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/support/TestContextKey.java:27-32]().
*   **Test Sharding**: E2E tests are split into 10 shards using `split-features.sh` for parallel execution in CI.

For details, see [End-to-End (Cucumber) Tests](#10.2).

Sources:
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/support/TestContextKey.java:25-80]()
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/loan/LoanStepDef.java:40-120]()
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/factory/LoanProductsRequestFactory.java:68-112]()

## Testing Infrastructure and Quality Tools

### Automated Quality Gates
Fineract enforces quality through several tools integrated into the Gradle build:
*   **SpotBugs/Checkstyle**: Static analysis and style enforcement.
*   **SonarQube**: Deep code analysis and coverage reporting.
*   **Allure**: Generates rich reports for Cucumber E2E tests.

### Test Data Factories and Helpers
The `fineract-e2e-tests-core` module provides request factories and error helpers:
*   `LoanProductsRequestFactory`: Creates configurations for various loan products (Flat, Declining Balance, Progressive).
*   `DefaultLoanProduct`: An enum defining standard product templates, such as `LP1_INTEREST_FLAT` or `LP2_DOWNPAYMENT_AUTO` [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/data/loanproduct/DefaultLoanProduct.java:21-45]().
*   `ErrorMessageHelper`: Provides standardized error message strings for assertions, such as `disburseDateFailure` or `repaymentUndoFailureDueToChargeOff` [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/helper/ErrorMessageHelper.java:84-147]().

**Test Execution Flow:**
```mermaid
sequenceDiagram
    participant Step as LoanStepDef
    participant Factory as LoanProductsRequestFactory
    participant Fineract as Fineract API
    participant Context as TestContextKey

    Step->>Factory: defaultLoanProductsRequestLP1()
    Factory-->>Step: PostLoanProductsRequest
    Step->>Fineract: execute POST /loanproducts
    Fineract-->>Step: CommandProcessingResult
    Step->>Context: Store result in LOAN_CREATE_RESPONSE
```

Sources:
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/factory/LoanProductsRequestFactory.java:68-112]()
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/data/loanproduct/DefaultLoanProduct.java:21-110]()
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/helper/ErrorMessageHelper.java:32-165]()

## Child Pages
*   [Integration Tests](#10.1)
*   [End-to-End (Cucumber) Tests](#10.2)

---

