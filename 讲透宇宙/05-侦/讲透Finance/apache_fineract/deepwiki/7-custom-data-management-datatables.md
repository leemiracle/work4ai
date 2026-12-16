<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 7 Custom Data Management (Datatables) · fetched 2026-11-12 -->

# Custom Data Management (Datatables)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fineract-client-feign/src/main/java/org/apache/fineract/client/feign/FineractMultipartEncoder.java](fineract-client-feign/src/main/java/org/apache/fineract/client/feign/FineractMultipartEncoder.java)
- [fineract-client-feign/src/main/java/org/apache/fineract/client/feign/services/InternalWorkingCapitalLoansApi.java](fineract-client-feign/src/main/java/org/apache/fineract/client/feign/services/InternalWorkingCapitalLoansApi.java)
- [fineract-client-feign/src/main/java/org/apache/fineract/client/feign/support/ApiResponseDecoder.java](fineract-client-feign/src/main/java/org/apache/fineract/client/feign/support/ApiResponseDecoder.java)
- [fineract-client-feign/src/test/java/org/apache/fineract/client/feign/support/ApiResponseDecoderTest.java](fineract-client-feign/src/test/java/org/apache/fineract/client/feign/support/ApiResponseDecoderTest.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/serialization/DatatableCommandFromApiJsonDeserializer.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/serialization/DatatableCommandFromApiJsonDeserializer.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/service/database/JdbcJavaType.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/service/database/JdbcJavaType.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/EntityTables.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/EntityTables.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/StatusEnum.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/StatusEnum.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/domain/ReportType.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/domain/ReportType.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/security/service/SqlInjectionPreventerService.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/security/service/SqlInjectionPreventerService.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/security/utils/ColumnValidator.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/security/utils/ColumnValidator.java)
- [fineract-core/src/main/java/org/apache/fineract/portfolio/note/domain/NoteType.java](fineract-core/src/main/java/org/apache/fineract/portfolio/note/domain/NoteType.java)
- [fineract-core/src/test/java/org/apache/fineract/infrastructure/core/service/database/JdbcJavaTypeTest.java](fineract-core/src/test/java/org/apache/fineract/infrastructure/core/service/database/JdbcJavaTypeTest.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/data/datatable/DatatableEntityType.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/data/datatable/DatatableEntityType.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/datatable/DatatablesStepDef.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/datatable/DatatablesStepDef.java)
- [fineract-e2e-tests-runner/src/test/resources/features/Datatables.feature](fineract-e2e-tests-runner/src/test/resources/features/Datatables.feature)
- [fineract-e2e-tests-runner/src/test/resources/features/WorkingCapitalDatatables.feature](fineract-e2e-tests-runner/src/test/resources/features/WorkingCapitalDatatables.feature)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/service/ConfigurationReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/service/ConfigurationReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResourceSwagger.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResourceSwagger.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableReadServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableReadServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableUtil.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableUtil.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableWriteServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableWriteServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/GenericDataServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/GenericDataServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/survey/service/WriteSurveyServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/survey/service/WriteSurveyServiceImpl.java)
- [fineract-provider/src/main/resources/db/changelog/tenant-store/parts/0011_standardize_character_set_and_collation.xml](fineract-provider/src/main/resources/db/changelog/tenant-store/parts/0011_standardize_character_set_and_collation.xml)
- [fineract-provider/src/main/resources/db/changelog/tenant/parts/0218_standardize_character_set_and_collation.xml](fineract-provider/src/main/resources/db/changelog/tenant/parts/0218_standardize_character_set_and_collation.xml)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableReadServiceImplCountTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableReadServiceImplCountTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableUtilTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableUtilTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableWriteServiceImplTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableWriteServiceImplTest.java)
- [fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/handler/CreateWorkingCapitalLoanDelinquencyActionCommandHandler.java](fineract-working-capital-loan/src/main/java/org/apache/fineract/portfolio/workingcapitalloan/handler/CreateWorkingCapitalLoanDelinquencyActionCommandHandler.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/SqlInjectionReportingServiceIntegrationTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/SqlInjectionReportingServiceIntegrationTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/common/system/DatatableHelper.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/common/system/DatatableHelper.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/datatable/DatatableAdvancedQueryTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/datatable/DatatableAdvancedQueryTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/datatable/DatatableIntegrationTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/datatable/DatatableIntegrationTest.java)

</details>



## Purpose and Scope

This document describes the **Datatables** system in Apache Fineract, which provides extensible custom data management capabilities without requiring code changes. Datatables allow financial institutions to add custom fields and tables to core Fineract entities (clients, loans, savings accounts, groups, etc.) to capture institution-specific data requirements.

This document covers:
- Datatable creation, registration, and lifecycle management.
- Column types, constraints, and validation rules.
- CRUD operations on datatable entries.
- Entity Datatable Checks (mandatory data entry enforcement).
- Advanced querying and filtering capabilities.
- Security measures including SQL injection prevention.

For deep technical details on implementation, see [Datatable API and Generic Data Service](#7.1). For information on the Excel-based data migration system, see [Bulk Import and Export](#7.2).

**Sources**: [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java:66-74]()

---

## System Architecture Overview

The Datatables system is built on a metadata-driven architecture that dynamically generates database tables and manages data without requiring application redeployment. The system supports multi-tenancy with proper security isolation.

### High-Level Architecture

```mermaid
graph TB
    subgraph "API Layer"
        API["DatatablesApiResource<br/>/v1/datatables"]
    end
    
    subgraph "Service Layer"
        WriteService["DatatableWriteServiceImpl<br/>Create/Update/Delete"]
        ReadService["DatatableReadServiceImpl<br/>Query/Retrieve"]
        GenericService["GenericDataServiceImpl<br/>ResultSet Processing"]
        ChecksService["EntityDatatableChecksReadPlatformServiceImpl<br/>Validation Enforcement"]
    end
    
    subgraph "Core Entities"
        Client["m_client"]
        Loan["m_loan"]
        Savings["m_savings_account"]
        Group["m_group"]
        LoanProduct["m_product_loan"]
        SavingsProduct["m_savings_product"]
        WCLoan["m_wc_loan"]
        WCLoanProduct["m_wc_loan_product"]
    end
    
    subgraph "Datatable Registry"
        Registry["x_registered_table<br/>- application_table_name<br/>- registered_table_name<br/>- entity_subtype<br/>- category"]
    end
    
    subgraph "Dynamic Tables"
        CustomTable1["dt_client_familydetails<br/>(custom columns)"]
        CustomTable2["dt_loan_collateral<br/>(custom columns)"]
    end
    
    subgraph "Entity Checks"
        ChecksTable["m_entity_datatable_check<br/>- entity<br/>- status<br/>- datatableName<br/>- productId"]
    end
    
    API --> WriteService
    API --> ReadService
    API --> ChecksService
    
    WriteService --> GenericService
    ReadService --> GenericService
    
    WriteService --> Registry
    ReadService --> Registry
    
    Registry --> Client
    Registry --> Loan
    Registry --> Savings
    Registry --> Group
    Registry --> LoanProduct
    Registry --> SavingsProduct
    Registry --> WCLoan
    Registry --> WCLoanProduct
    
    CustomTable1 -.->|FK| Client
    CustomTable2 -.->|FK| Loan
    
    ChecksService --> ChecksTable
    ChecksTable --> Registry
```

**Sources**: 
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java:78-83]()
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/EntityTables.java:38-52]()
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/GenericDataServiceImpl.java:61-68]()

---

## Datatable Creation and Registration

### Datatable Structure

A datatable is a custom database table with the following characteristics:

- **Registration**: Must be registered in `x_registered_table` to associate with a core entity. [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/service/ConfigurationReadPlatformServiceImpl.java:63-64]()
- **Naming Convention**: Custom name provided during creation, typically prefixed to avoid collisions. [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java:117-118]()
- **Primary Key**: 
  - One-to-one: Uses the foreign key to the parent entity as the primary key. [fineract-e2e-tests-runner/src/test/resources/features/WorkingCapitalDatatables.feature:7-11]()
  - One-to-many (`multiRow=true`): Generates an `id` column as an auto-increment primary key. [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableWriteServiceImpl.java:43-46]()
- **Foreign Key**: Column linking to the parent entity (e.g., `client_id`, `loan_id`, `wc_loan_id`). [fineract-e2e-tests-runner/src/test/resources/features/WorkingCapitalDatatables.feature:14-18]()

### Supported Application Tables

The `EntityTables` enum and API constants define the core tables that can host datatables:

| Entity | Application Table | Foreign Key Column |
|--------|-------------------|--------------------|
| Client | `m_client` | `client_id` |
| Group | `m_group` | `group_id` |
| Loan | `m_loan` | `loan_id` |
| Savings | `m_savings_account` | `savings_account_id` |
| Working Capital Loan | `m_wc_loan` | `wc_loan_id` |
| Working Capital Product | `m_wc_loan_product` | `wc_product_loan_id` |

**Sources**: 
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/EntityTables.java:38-52]()
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java:120-123]()

---

## Column Types and Security

### Supported Column Types

The Datatables system maps API column types to database-specific JDBC types via `JdbcJavaType`.

```mermaid
graph LR
    subgraph "API Input Types"
        String["String"]
        Number["Number"]
        Boolean["Boolean"]
        Decimal["Decimal"]
        Date["Date"]
        DateTime["DateTime"]
        Text["Text"]
        Dropdown["Dropdown"]
    end
    
    subgraph "JDBC Mapping (JdbcJavaType)"
        VARCHAR["VARCHAR"]
        BIGINT["BIGINT"]
        BIT["BIT/BOOL"]
        DECIMAL["DECIMAL"]
        DATE["DATE"]
        TIMESTAMP["TIMESTAMP"]
    end
    
    String --> VARCHAR
    Number --> BIGINT
    Boolean --> BIT
    Decimal --> DECIMAL
    Date --> DATE
    DateTime --> TIMESTAMP
    Text --> VARCHAR
    Dropdown --> VARCHAR
```

**Sources**:
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/service/database/JdbcJavaType.java:27-98]()
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java:138-140]()

### Security and SQL Injection Prevention

Fineract employs strict validation to prevent SQL injection when dealing with dynamic datatables:
- **SqlInjectionPreventerService**: Used to sanitize inputs and validate report SQL. [fineract-core/src/main/java/org/apache/fineract/infrastructure/security/service/SqlInjectionPreventerService.java:1-64]()
- **ColumnValidator**: Validates that column names and table names provided in requests match allowed patterns and do not contain malicious fragments. [fineract-core/src/main/java/org/apache/fineract/infrastructure/security/utils/ColumnValidator.java]()
- **GenericDataServiceImpl**: Uses parameterized queries and `JdbcTemplate` for safe data retrieval. [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/GenericDataServiceImpl.java:72-88]()

---

## Entity Datatable Checks

Entity Datatable Checks enforce mandatory data entry at specific lifecycle stages (e.g., requiring a "Family Details" datatable entry before a Client can be "Activated").

- **Status Enforcement**: Checks are linked to `StatusEnum` values (e.g., `ACTIVATE`, `APPROVE`, `DISBURSE`). [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/StatusEnum.java:21-36]()
- **Product Scope**: Checks can be global or restricted to specific products (Loan or Savings). [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/service/DatatableWriteServiceImpl.java:99-100]()

**Sources**:
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/EntityTables.java:71-80]()
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/dataqueries/data/StatusEnum.java:21-36]()

---

## Advanced Querying

Datatables support advanced filtering through the `AdvancedQueryData` structure, allowing complex logical operations (`EQ`, `GT`, `IN`, `BTW`) on custom fields.

**Sources**:
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/dataqueries/api/DatatablesApiResource.java:60]()
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/datatable/DatatableAdvancedQueryTest.java:21-30]()
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/datatable/DatatableAdvancedQueryTest.java:56-68]()

---

## Child Pages

For more detailed technical information, please refer to the following child pages:

- [Datatable API and Generic Data Service](#7.1) — Details on `GenericDataServiceImpl`, `DatatableUtil`, SQL injection prevention, and entity checks implementation.
- [Bulk Import and Export](#7.2) — Details on the `BulkImportWorkbookPopulatorService` and Excel-based import handlers for custom data.

---

