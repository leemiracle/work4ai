<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.atr-rat-excludes-bin.txt](.atr-rat-excludes-bin.txt)
- [.atr-rat-excludes-src.txt](.atr-rat-excludes-src.txt)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/main/groovy/org.apache.fineract.dependencies.gradle](buildSrc/src/main/groovy/org.apache.fineract.dependencies.gradle)
- [config/docker/env/kafka-server.env](config/docker/env/kafka-server.env)
- [custom/docker/build.gradle](custom/docker/build.gradle)
- [docker-compose-postgresql-kafka.yml](docker-compose-postgresql-kafka.yml)
- [docker-compose-postgresql.yml](docker-compose-postgresql.yml)
- [docker-compose.yml](docker-compose.yml)
- [fineract-client-feign/dependencies.gradle](fineract-client-feign/dependencies.gradle)
- [fineract-client/dependencies.gradle](fineract-client/dependencies.gradle)
- [fineract-doc/.asciidoctorconfig](fineract-doc/.asciidoctorconfig)
- [fineract-doc/build.gradle](fineract-doc/build.gradle)
- [fineract-doc/src/docs/en/chapters/features/capitalized-income.adoc](fineract-doc/src/docs/en/chapters/features/capitalized-income.adoc)
- [fineract-doc/src/docs/en/chapters/features/journal-entry-aggregation.adoc](fineract-doc/src/docs/en/chapters/features/journal-entry-aggregation.adoc)
- [fineract-doc/src/docs/en/chapters/release/configuration-email.adoc](fineract-doc/src/docs/en/chapters/release/configuration-email.adoc)
- [fineract-doc/src/docs/en/chapters/release/configuration-gpg.adoc](fineract-doc/src/docs/en/chapters/release/configuration-gpg.adoc)
- [fineract-doc/src/docs/en/chapters/release/configuration.adoc](fineract-doc/src/docs/en/chapters/release/configuration.adoc)
- [fineract-doc/src/docs/en/chapters/release/index.adoc](fineract-doc/src/docs/en/chapters/release/index.adoc)
- [fineract-doc/src/docs/en/chapters/release/maintenance.adoc](fineract-doc/src/docs/en/chapters/release/maintenance.adoc)
- [fineract-doc/src/docs/en/chapters/release/process.adoc](fineract-doc/src/docs/en/chapters/release/process.adoc)
- [fineract-doc/src/docs/en/colophon.adoc](fineract-doc/src/docs/en/colophon.adoc)
- [fineract-doc/src/docs/en/config.adoc](fineract-doc/src/docs/en/config.adoc)
- [fineract-doc/src/docs/en/faq.adoc](fineract-doc/src/docs/en/faq.adoc)
- [fineract-doc/src/docs/en/index.adoc](fineract-doc/src/docs/en/index.adoc)
- [fineract-doc/src/docs/en/introduction.adoc](fineract-doc/src/docs/en/introduction.adoc)
- [fineract-e2e-tests-core/build.gradle](fineract-e2e-tests-core/build.gradle)
- [fineract-e2e-tests-runner/build.gradle](fineract-e2e-tests-runner/build.gradle)
- [fineract-investor/src/main/resources/db/changelog/tenant/module/investor/parts/0021_external_owner_reference_in_journal_entry_aggregation.xml](fineract-investor/src/main/resources/db/changelog/tenant/module/investor/parts/0021_external_owner_reference_in_journal_entry_aggregation.xml)
- [fineract-provider/build.gradle](fineract-provider/build.gradle)
- [fineract-provider/dependencies.gradle](fineract-provider/dependencies.gradle)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/aggregationjob/JournalEntryAggregationJobConstant.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/aggregationjob/JournalEntryAggregationJobConstant.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/aggregationjob/JournalEntryAggregationJobExecutionDecider.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/aggregationjob/JournalEntryAggregationJobExecutionDecider.java)
- [fineract-war/build.gradle](fineract-war/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [integration-tests/build.gradle](integration-tests/build.gradle)
- [integration-tests/dependencies.gradle](integration-tests/dependencies.gradle)
- [oauth2-tests/build.gradle](oauth2-tests/build.gradle)
- [oauth2-tests/dependencies.gradle](oauth2-tests/dependencies.gradle)
- [renovate.json](renovate.json)
- [settings.gradle](settings.gradle)
- [twofactor-tests/build.gradle](twofactor-tests/build.gradle)
- [twofactor-tests/dependencies.gradle](twofactor-tests/dependencies.gradle)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to Apache Fineract, an open-source core banking platform. It covers the system's architecture, key domains, technology stack, and module organization. This overview is intended for developers, architects, and technical stakeholders who need to understand the system's structure before diving into specific subsystems.

For detailed information on specific components:
- Build and deployment details: see [Build and Deployment](#2)
- Security and multi-tenancy implementation: see [Multi-Tenancy and Security](#3.1)
- Loan management implementation: see [Loan Management System](#4)
- Accounting system details: see [Accounting and Financial Reporting](#6)

---

## What is Apache Fineract?

Apache Fineract is an enterprise-grade, open-source core banking platform designed to provide financial services infrastructure for microfinance institutions, credit unions, and small banks. The system is built to be flexible, extensible, and capable of serving both small single-branch institutions and large multi-country financial organizations with hundreds of branches [README.md:10-15]().

**Key Characteristics:**
- **Multi-tenant architecture**: Supports multiple financial institutions on a single deployment with complete data isolation.
- **REST API-first**: Provides a comprehensive API for all banking operations; no built-in UI.
- **Database flexibility**: Standardized on PostgreSQL 18.0+, with legacy support for MariaDB and MySQL being deprecated [README.md:33-33]().
- **Cloud-native**: Containerized deployment via Docker/Kubernetes with horizontal scalability [README.md:5-6]().
- **Extensive Module System**: Composed of over 20 specialized modules including `fineract-progressive-loan`, `fineract-investor`, and `fineract-working-capital-loan` [build.gradle:26-63]().

**Sources:** [README.md:1-15](), [README.md:30-34](), [build.gradle:26-63]()

---

## High-Level Architecture

The following diagram illustrates the major layers and components of Apache Fineract, mapping natural language concepts to specific code entities.

### System Components and Data Flow
```mermaid
graph TB
    subgraph "Client_Applications"
        WebApp["Web Applications"]
        MobileApp["Mobile Applications"]
        FineractClient["fineract-client (SDK)"]
    end
    
    subgraph "API_Layer"
        direction TB
        ClientsAPI["ClientsApiResource"]
        LoansAPI["LoansApiResource"]
        SavingsAPI["SavingsAccountsApiResource"]
        DatatablesAPI["DatatablesApiResource"]
    end
    
    subgraph "Infrastructure_&_Security"
        Security["PlatformSecurityContext"]
        TenantFilter["TenantAwareTenantIdentifierFilter"]
        Events["BusinessEventNotifierService"]
    end
    
    subgraph "Service_Layer"
        LoanWrite["LoanWritePlatformService"]
        SavingsWrite["SavingsAccountWritePlatformService"]
        AcctWrite["JournalEntryWritePlatformService"]
        COB["LoanCOBManagerConfiguration"]
    end
    
    subgraph "Domain_Layer"
        LoanEntity["Loan"]
        SavingsEntity["SavingsAccount"]
        JournalEntry["JournalEntry"]
    end
    
    subgraph "Data_Persistence"
        TenantDB[("Tenant DB (PostgreSQL)<br/>m_loan, m_savings_account")]
        Liquibase["Liquibase Migrations"]
    end
    
    FineractClient --> LoansAPI
    LoansAPI --> TenantFilter
    TenantFilter --> Security
    Security --> LoanWrite
    
    LoanWrite --> LoanEntity
    LoanWrite --> Events
    COB --> LoanWrite
    
    LoanEntity --> TenantDB
    SavingsEntity --> TenantDB
    JournalEntry --> TenantDB
    Liquibase --> TenantDB
```

**Architecture Layers:**

1.  **API Layer**: RESTful endpoints defined in JAX-RS resource classes. All requests must include the `Fineract-Platform-TenantId` header for routing [README.md:105-105]().
2.  **Infrastructure Layer**: Handles cross-cutting concerns. `TenantAwareTenantIdentifierFilter` extracts tenant information, while `BusinessEventNotifierService` manages the transactional outbox for external events [fineract-provider/dependencies.gradle:45-45]().
3.  **Service Layer**: Implements business logic. This layer is increasingly modularized, with logic split across `fineract-loan`, `fineract-savings`, and specialized modules like `fineract-progressive-loan` [build.gradle:47-48](), [build.gradle:59-59]().
4.  **Domain Layer**: JPA entities (e.g., `Loan`, `SavingsAccount`) represent core business concepts and state.
5.  **Data Layer**: Uses a schema-per-tenant isolation strategy. Liquibase manages schema versioning across all tenant databases [fineract-provider/build.gradle:143-143]().

**Sources:** [fineract-provider/dependencies.gradle:27-48](), [fineract-provider/build.gradle:123-144](), [README.md:98-113]()

---

## Core Domains

### Loan Management Domain
The most complex subsystem, managing the entire credit lifecycle. It has been significantly enhanced with the `fineract-progressive-loan` and `fineract-working-capital-loan` modules.

### Loan Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Submitted: LoanWritePlatformService.submitApplication()
    Submitted --> Approved: approveApplication()
    Submitted --> Rejected: rejectApplication()
    
    Approved --> Active: disburseLoan()
    
    state Active {
        direction LR
        Repayment --> Accrual
        Accrual --> Chargeback
    }
    
    Active --> WrittenOff: writeOff()
    Active --> Closed: Final Repayment
    
    Closed --> [*]
```

**Key Components:**
- **LoanWritePlatformService**: The primary orchestrator for loan operations [fineract-provider/dependencies.gradle:37-37]().
- **ProgressiveLoanScheduleGenerator**: Handles complex interest calculations and schedule generation for progressive loan products [build.gradle:60-60]().
- **LoanCOBManagerConfiguration**: Manages the Close of Business (COB) batch processing for loans [fineract-provider/dependencies.gradle:28-28]().

**Sources:** [build.gradle:47-47](), [build.gradle:59-61](), [fineract-provider/dependencies.gradle:37-37]()

### Savings and Deposits
Handles various deposit products including regular savings, fixed deposits, and recurring deposits.
- **SavingsAccountWritePlatformService**: Manages the lifecycle and transactions of savings accounts [fineract-provider/dependencies.gradle:38-38]().
- **Interest Posting**: Automated via Spring Batch jobs such as `PostInterestForSavingTasklet`.

**Sources:** [build.gradle:48-48](), [fineract-provider/dependencies.gradle:38-38]()

### Accounting and Financial Reporting
Integrates all financial transactions into the General Ledger (GL).
- **JournalEntryWritePlatformService**: Responsible for double-entry bookkeeping [fineract-provider/dependencies.gradle:33-33]().
- **Accrual Processing**: Supports both periodic and transaction-level accruals via `AccrualBasedAccountingProcessorForLoan`.

**Sources:** [build.gradle:38-38](), [fineract-provider/dependencies.gradle:33-33]()

---

## Technology Stack

### Runtime Environment

| Category | Technology | Version | Purpose |
| :--- | :--- | :--- | :--- |
| Runtime | Java (Azul Zulu) | 21+ | Primary execution environment [README.md:34-34]() |
| Framework | Spring Boot | 3.5.15 | Application framework and dependency injection [build.gradle:120-120]() |
| ORM | EclipseLink | 4.0.9 | JPA implementation for data persistence [build.gradle:102-102]() |
| Database | PostgreSQL | 18.0+ | Primary relational database [README.md:33-33]() |
| Batch | Spring Batch | 5.x | High-volume background processing (COB, Interest) [fineract-provider/dependencies.gradle:69-69]() |
| Migration | Liquibase | 4.33.0 | Database schema versioning and migrations [renovate.json:39-42]() |
| Build | Gradle | 8.14.5 | Build automation and dependency management [gradle/wrapper/gradle-wrapper.properties:3-3]() |

**Sources:** [build.gradle:100-137](), [buildSrc/src/main/groovy/org.apache.fineract.dependencies.gradle:23-40](), [README.md:30-36]()

---

## Module Structure

Fineract is organized as a multi-module project to separate concerns and allow for modular deployments.

```mermaid
graph LR
    subgraph "Core_Modules"
        Core["fineract-core"]
        SecurityMod["fineract-security"]
        CommandMod["fineract-command"]
    end
    
    subgraph "Domain_Modules"
        LoanMod["fineract-loan"]
        ProgLoanMod["fineract-progressive-loan"]
        SavingsMod["fineract-savings"]
        AccountingMod["fineract-accounting"]
    end
    
    subgraph "Application_Layer"
        Provider["fineract-provider (Main)"]
        COBMod["fineract-cob"]
    end
    
    Provider --> Core
    Provider --> LoanMod
    Provider --> SavingsMod
    Provider --> AccountingMod
    Provider --> SecurityMod
    COBMod --> Provider
```

**Key Modules:**
- `fineract-core`: Contains base classes, utilities, and common domain logic [build.gradle:28-28]().
- `fineract-provider`: The main executable module containing the Spring Boot application and REST resources [fineract-provider/build.gradle:19-19]().
- `fineract-progressive-loan`: Implements the advanced progressive loan model and schedule generator [build.gradle:59-60]().
- `fineract-investor`: Manages external asset ownership and investor-related accounting [build.gradle:42-42]().

**Sources:** [build.gradle:26-63](), [fineract-provider/dependencies.gradle:27-48]()

---

## Next Steps

To learn more about specific components:
- **Build System**: See [Gradle Build System and Module Structure](#2.1)
- **Security Implementation**: See [Multi-Tenancy and Security](#3.1)
- **Loan Products**: See [Loan Products and Configuration](#4.1)
- **API Development**: See [REST API Layer](#8)
- **Testing**: See [Testing Strategy and Quality Assurance](#10)

**Sources:** [README.md:1-132](), [build.gradle:1-166]()

---

