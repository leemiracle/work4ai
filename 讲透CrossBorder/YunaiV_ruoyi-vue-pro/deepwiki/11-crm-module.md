<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 11 CRM Module · fetched 2026-11-17 -->

# CRM Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/business/CrmBusinessController.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/business/CrmBusinessController.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/contact/CrmContactController.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/contact/CrmContactController.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/performance/CrmPerformanceConfigController.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/performance/CrmPerformanceConfigController.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/performance/vo/config/CrmPerformanceConfigSaveReqVO.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/performance/vo/config/CrmPerformanceConfigSaveReqVO.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/CrmStatisticsPerformanceTargetController.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/CrmStatisticsPerformanceTargetController.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/CrmStatisticsProductController.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/CrmStatisticsProductController.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/vo/performance/CrmStatisticsPerformanceTargetReqVO.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/vo/performance/CrmStatisticsPerformanceTargetReqVO.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/vo/product/CrmStatisticsProductReqVO.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/vo/product/CrmStatisticsProductReqVO.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/mysql/business/CrmBusinessMapper.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/mysql/business/CrmBusinessMapper.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/enums/ErrorCodeConstants.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/enums/ErrorCodeConstants.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/business/CrmBusinessService.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/business/CrmBusinessService.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/business/CrmBusinessServiceImpl.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/business/CrmBusinessServiceImpl.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/contact/CrmContactService.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/contact/CrmContactService.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/contact/CrmContactServiceImpl.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/contact/CrmContactServiceImpl.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/customer/CrmCustomerServiceImpl.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/customer/CrmCustomerServiceImpl.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/performance/CrmPerformanceConfigService.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/performance/CrmPerformanceConfigService.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/performance/CrmPerformanceConfigServiceImpl.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/performance/CrmPerformanceConfigServiceImpl.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/permission/CrmOwnerRecordService.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/permission/CrmOwnerRecordService.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/permission/CrmOwnerRecordServiceImpl.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/permission/CrmOwnerRecordServiceImpl.java)
- [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/permission/bo/CrmOwnerRecordCreateReqBO.java](yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/permission/bo/CrmOwnerRecordCreateReqBO.java)
- [yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/controller/admin/address/vo/AddressRespVO.java](yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/controller/admin/address/vo/AddressRespVO.java)
- [yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/convert/address/AddressConvert.java](yudao-module-member/src/main/java/cn/iocoder/yudao/module/member/convert/address/AddressConvert.java)

</details>



The CRM (Customer Relationship Management) module is designed to manage the complete sales lifecycle, from initial leads and customer acquisition to contract execution and payment collection. It provides a centralized platform for sales teams to track interactions, manage business opportunities, and analyze sales performance.

### Module Overview

The CRM system is built around several core entities that represent different stages of the sales funnel. These entities are governed by a robust permission system and integrated with sales statistics to provide actionable insights.

CRM Data Relationship
```mermaid
graph TD
    "CrmClueDO" -- "Transfers to" --> "CrmCustomerDO"
    "CrmCustomerDO" -- "Has many" --> "CrmContactDO"
    "CrmCustomerDO" -- "Has many" --> "CrmBusinessDO"
    "CrmBusinessDO" -- "Links to" --> "CrmContractDO"
    "CrmContractDO" -- "Generates" --> "CrmReceivablePlanDO"
    "CrmReceivablePlanDO" -- "Tracked by" --> "CrmReceivableDO"
    "CrmCustomerDO" -- "Followed up by" --> "CrmFollowUpRecordDO"
```
Sources: [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/enums/common/CrmBizTypeEnum.java:1-50](), [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/customer/CrmCustomerServiceImpl.java:83-90]()

---

### Core Components

#### 1. Customer and Lead Management
This component manages the entry point of the sales funnel. It handles **Clues** (potential leads) and their conversion into **Customers**. It includes features for managing the **Customer Pool** (Public Sea), where unassigned customers are returned for other sales representatives to claim.

*   **Lead Conversion**: Logic for transforming a `CrmClueDO` into a `CrmCustomerDO`.
*   **Customer Pool**: Rules defined in `CrmCustomerPoolConfigDO` determine when customers are moved to the public pool based on inactivity.
*   **Permission Control**: Uses `CrmPermissionService` to manage `OWNER`, `WRITE`, and `READ` levels for different sales staff.

For details, see [Customer and Lead Management](#11.1).

#### 2. Business and Contact Management
Once a lead becomes a customer, the system tracks specific **Business Opportunities** and individual **Contacts** within the customer organization.

*   **Business Opportunities**: Managed via `CrmBusinessService`, tracking potential deals, their status (using `CrmBusinessStatusDO`), and associated products (`CrmBusinessProductDO`).
*   **Contacts**: Managed via `CrmContactService`, maintaining person-level relationships within a customer account.

Service Layer Integration
```mermaid
graph LR
    subgraph "Controller Layer"
        "CrmBusinessController"
        "CrmContactController"
    end
    
    subgraph "Service Layer"
        "CrmBusinessServiceImpl"
        "CrmContactServiceImpl"
        "CrmPermissionService"
    end

    subgraph "Persistence Layer"
        "CrmBusinessMapper"
        "CrmContactMapper"
    end

    "CrmBusinessController" --> "CrmBusinessServiceImpl"
    "CrmContactController" --> "CrmContactServiceImpl"
    "CrmBusinessServiceImpl" --> "CrmBusinessMapper"
    "CrmContactServiceImpl" --> "CrmContactMapper"
    "CrmBusinessServiceImpl" -- "Checks" --> "CrmPermissionService"
```
Sources: [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/business/CrmBusinessController.java:54-70](), [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/business/CrmBusinessServiceImpl.java:61-87](), [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/mysql/business/CrmBusinessMapper.java:24-25]()

#### 3. Contracts, Receivables, and Performance
The final stage of the CRM lifecycle involves formalizing deals and tracking financial performance.

*   **Contracts**: `CrmContractDO` represents the legal agreement. Contracts often require approval flows (integrated with the BPM module).
*   **Receivables**: `CrmReceivablePlanDO` schedules expected payments, while `CrmReceivableDO` records actual money received.
*   **Performance Tracking**: Managed by `CrmPerformanceConfigService`, allowing managers to set sales targets (via `CrmPerformanceConfigDO`) and track completion rates.

For details, see [Contracts, Receivables, and Performance](#11.2).

---

### Key Technical Patterns

#### Permission and Ownership
The CRM module implements a specialized permission system. Every major entity (Customer, Business, Contact, etc.) has an "Owner" (`ownerUserId`). 
*   **Ownership Transfer**: Handled by methods like `transferBusiness` or `transferCustomer`, which update the `ownerUserId` and record the change in `CrmOwnerRecordDO`.
*   **Data Isolation**: `CrmPermissionUtils.appendPermissionCondition` is used in Mappers to ensure users only see data they own or have been granted access to.

#### Audit Logging
Operations are extensively logged using the `@LogRecord` annotation to provide a full audit trail of customer interactions and status changes.
*   Example: `CRM_BUSINESS_UPDATE_SUCCESS` logs when a business opportunity is modified.

Sources: [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/business/CrmBusinessServiceImpl.java:126-128](), [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/dal/mysql/business/CrmBusinessMapper.java:46-56](), [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/service/permission/CrmOwnerRecordServiceImpl.java:1-30]()

### Sales Analytics
The module includes comprehensive statistics for sales management:
*   **Funnel Analysis**: Track conversion rates across business statuses.
*   **Product Analysis**: Use `CrmStatisticsProductReqVO` to analyze which products are driving revenue.
*   **Performance Analysis**: Compare actual receivables against targets set in `CrmStatisticsPerformanceTargetReqVO`.

Sources: [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/vo/product/CrmStatisticsProductReqVO.java:15-44](), [yudao-module-crm/src/main/java/cn/iocoder/yudao/module/crm/controller/admin/statistics/vo/performance/CrmStatisticsPerformanceTargetReqVO.java:11-35]()

---

