<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 8 Partner & Company Management · fetched 2026-11-17 -->

# Partner & Company Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/analytics/src/AnalyticServiceProvider.php](plugins/webkul/analytics/src/AnalyticServiceProvider.php)
- [plugins/webkul/contacts/src/ContactServiceProvider.php](plugins/webkul/contacts/src/ContactServiceProvider.php)
- [plugins/webkul/employees/src/EmployeeServiceProvider.php](plugins/webkul/employees/src/EmployeeServiceProvider.php)
- [plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php](plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php)
- [plugins/webkul/partners/database/migrations/2026_07_30_100000_null_company_on_non_user_partners.php](plugins/webkul/partners/database/migrations/2026_07_30_100000_null_company_on_non_user_partners.php)
- [plugins/webkul/partners/resources/lang/en/enums/account-type.php](plugins/webkul/partners/resources/lang/en/enums/account-type.php)
- [plugins/webkul/partners/resources/lang/en/filament/resources/address.php](plugins/webkul/partners/resources/lang/en/filament/resources/address.php)
- [plugins/webkul/partners/src/Enums/AccountType.php](plugins/webkul/partners/src/Enums/AccountType.php)
- [plugins/webkul/partners/src/Filament/Resources/AddressResource.php](plugins/webkul/partners/src/Filament/Resources/AddressResource.php)
- [plugins/webkul/partners/src/Models/Address.php](plugins/webkul/partners/src/Models/Address.php)
- [plugins/webkul/partners/src/Models/Partner.php](plugins/webkul/partners/src/Models/Partner.php)
- [plugins/webkul/partners/src/PartnerServiceProvider.php](plugins/webkul/partners/src/PartnerServiceProvider.php)
- [plugins/webkul/payments/src/PaymentServiceProvider.php](plugins/webkul/payments/src/PaymentServiceProvider.php)
- [plugins/webkul/projects/src/ProjectServiceProvider.php](plugins/webkul/projects/src/ProjectServiceProvider.php)
- [plugins/webkul/recruitments/src/RecruitmentServiceProvider.php](plugins/webkul/recruitments/src/RecruitmentServiceProvider.php)
- [plugins/webkul/time-off/database/migrations/2025_08_13_120000_alter_private_name_column_in_time_off_leaves_table.php](plugins/webkul/time-off/database/migrations/2025_08_13_120000_alter_private_name_column_in_time_off_leaves_table.php)
- [plugins/webkul/time-off/src/TimeOffServiceProvider.php](plugins/webkul/time-off/src/TimeOffServiceProvider.php)

</details>



## Purpose and Scope

This document provides a high-level overview of the Partner and Company management systems in Aureus ERP. The `Partner` model serves as a unified entity for customers, vendors, and contacts across Sales, Purchase, and Accounting modules [plugins/webkul/partners/src/Models/Partner.php:29-33](). The `Company` model implements multi-tenancy with hierarchical branch structures. 

For detailed technical documentation on partner models, relation managers, and schema contributions, see [Partner Configuration](#8.1). For details on company resources, branch hierarchies, and data isolation, see [Company and Branch Management](#8.2).

Related pages: [Customer Management](#4.3), [Vendor Management](#5.2), [User Management](#9.1).

## Module Overview

The system provides two core management components:
1. **Partner Management**: Unified entity representing customers, vendors, and contacts with address books, bank accounts, and tags.
2. **Company Management**: Multi-tenant organization structure supporting hierarchical branches, default company context, and company-scoped data isolation.

### System Architecture

```mermaid
graph TB
    subgraph "Data Models"
        Partner["Partner Model<br/>plugins/webkul/partners/src/Models/Partner.php"]
        Company["Company Model<br/>plugins/webkul/support/src/Models/Company.php"]
    end
    
    subgraph "Child Modules"
        PartnerConfig["8.1 Partner Configuration"]
        CompanyConfig["8.2 Company & Branch Management"]
    end
    
    Company -->|"parent_id (branches)"| Company
    Company -->|"partner_id"| Partner
    Partner -->|"addresses / contacts"| Partner
    
    PartnerConfig --> Partner
    CompanyConfig --> Company
```

Sources: [plugins/webkul/partners/src/Models/Partner.php:1-175](), [plugins/webkul/partners/src/PartnerServiceProvider.php:1-43]()

## Partner Entities Overview

The `Partner` model (`partners_partners` table) acts as the central repository for all external entities such as customers, vendors, suppliers, and internal employee-linked contacts [plugins/webkul/partners/src/Models/Partner.php:29-37](). Partners support hierarchical parent-child relationships where sub-records represent addresses or individual contacts [plugins/webkul/partners/src/Models/Partner.php:135-146]().

For detailed configuration of schemas, tables, and relation managers, see [Partner Configuration](#8.1).

Sources: [plugins/webkul/partners/src/Models/Partner.php:29-175](), [plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php:1-51]()

## Company and Multi-Tenancy Overview

Companies represent the top-level tenants and operational branches within Aureus ERP. The system uses hierarchical company structures via `parent_id` and enforces company-scoped data isolation across transactions and master data. Users navigate and interact within specific company contexts determined by `default_company_id` and `allowedCompanies()`.

For detailed implementation of `CompanyResource`, branch relation managers, and scoping guards, see [Company and Branch Management](#8.2).

Sources: [plugins/webkul/partners/src/Models/Partner.php:27](), [plugins/webkul/partners/src/PartnerServiceProvider.php:1-43]()

---

