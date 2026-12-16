<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction Templates · fetched 2026-11-12 -->

# Transaction Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transaction_templates.go](pkg/api/transaction_templates.go)
- [pkg/errs/transaction_template.go](pkg/errs/transaction_template.go)
- [pkg/models/transaction_template.go](pkg/models/transaction_template.go)
- [pkg/services/transaction_templates.go](pkg/services/transaction_templates.go)
- [pkg/services/transactions_test.go](pkg/services/transactions_test.go)
- [src/components/base/ScheduleFrequencySelectionBase.ts](src/components/base/ScheduleFrequencySelectionBase.ts)
- [src/components/desktop/ScheduleFrequencySelect.vue](src/components/desktop/ScheduleFrequencySelect.vue)
- [src/components/desktop/TwoColumnSelect.vue](src/components/desktop/TwoColumnSelect.vue)
- [src/components/mobile/ScheduleFrequencySheet.vue](src/components/mobile/ScheduleFrequencySheet.vue)
- [src/lib/ui/desktop.ts](src/lib/ui/desktop.ts)
- [src/models/transaction_template.ts](src/models/transaction_template.ts)

</details>



## Purpose and Overview

Transaction Templates provide a system for storing reusable transaction configurations that enable quick entry or automated creation of recurring transactions in ezBookkeeping. This feature is designed to reduce manual data entry for users who frequently record the same types of transactions, such as monthly rent, utility bills, or daily expenses.

There are two primary use cases for transaction templates managed by `TransactionTemplatesApi`:
1. **Manual Quick Entry**: Users create templates for commonly used transactions and add new transactions based on these templates with minimal input.
2. **Scheduled Automated Creation**: Templates can be configured to automatically generate transactions at specified frequencies (daily, weekly, monthly, yearly, or every N days) to automate recurring payments or receipts.

Sources: [pkg/api/transaction_templates.go:21-40](), [pkg/services/transaction_templates.go:15-31](), [src/components/desktop/ScheduleFrequencySelect.vue:88-98](), [src/components/mobile/ScheduleFrequencySheet.vue:95-106]()

---

## Template Types

Transaction templates are distinguished by their functional purpose using the enum `TransactionTemplateType`:

| Template Type | Backend Constant                   | Purpose                | Behavior                               |
|---------------|-----------------------------------|------------------------|--------------------------------------|
| 1             | `TRANSACTION_TEMPLATE_TYPE_NORMAL` | Quick Entry Templates   | Manual templates for on-demand use.  |
| 2             | `TRANSACTION_TEMPLATE_TYPE_SCHEDULE`| Scheduled Templates    | Automatically execute transactions   |

In the backend Go code, these types are defined as constants [pkg/models/transaction_template.go:14-17]() and assigned in the API handler logic [pkg/api/transaction_templates.go:53-56](). The frontend uses analogous constants to control UI behavior and template selection [src/models/transaction_template.ts:7-16]().

Sources: [pkg/api/transaction_templates.go:53-56](), [pkg/models/transaction_template.go:14-17](), [src/models/transaction_template.ts:7-16]()

---

## Template Data Model

### Core Template Structure

Transaction templates extend standard transaction fields with scheduling metadata, display ordering, and visibility attributes.

Title: "Transaction Template Class Relationships"

```mermaid
classDiagram
    class Transaction {
        +string id
        +int type
        +string categoryId
        +string sourceAccountId
        +string destinationAccountId
        +int64 sourceAmount
        +int64 destinationAmount
        +bool hideAmount
        +string[] tagIds
        +string comment
    }

    class TransactionTemplate {
        +int templateType
        +string name
        +int scheduledFrequencyType
        +string scheduledFrequency
        +TextualYearMonthDay scheduledStartDate
        +TextualYearMonthDay scheduledEndDate
        +int scheduledAt
        +int16 scheduledTimezoneUtcOffset
        +int displayOrder
        +bool hidden
    }

    Transaction <|-- TransactionTemplate
```

Sources: [pkg/models/transaction_template.go:33-60](), [src/models/transaction_template.ts:7-29]()

### Fields Summary

- **TemplateId**: Unique identifier for the template.
- **Uid**: User ID owning the template.
- **Deleted**: Soft delete flag.
- **TemplateType**: Normal or Scheduled [pkg/models/transaction_template.go:14-17]().
- **Name**: User-friendly template name.
- **Type**: Underlying transaction type.
- **CategoryId, AccountId, RelatedAccountId**: Linked category and accounts.
- **ScheduledFrequencyType**: Enum indicating schedule frequency (disabled, daily, weekly, etc). [pkg/models/transaction_template.go:23-30]()
- **ScheduledFrequency**: Encoded numeric or textual value describing the schedule (e.g., "1,3,5" for days of week). [pkg/models/transaction_template.go:43]()
- **ScheduledStartTime/EndTime**: Optional times between which scheduled transactions are active. [pkg/models/transaction_template.go:44-45]()
- **ScheduledAt**: Scheduled execution time of day. [pkg/models/transaction_template.go:46]()
- **ScheduledTimezoneUtcOffset**: Timezone offset for scheduling. [pkg/models/transaction_template.go:48]()
- **TagIds**: Comma-separated tag identifiers. [pkg/models/transaction_template.go:49]()
- **Amount, RelatedAccountAmount**: Transaction amounts. [pkg/models/transaction_template.go:50-52]()
- **HideAmount**: Boolean to optionally hide amounts. [pkg/models/transaction_template.go:53]()
- **Comment**: Optional description. [pkg/models/transaction_template.go:54]()
- **DisplayOrder**: Sorting priority. [pkg/models/transaction_template.go:55]()
- **Hidden**: Visibility flag. [pkg/models/transaction_template.go:56]()

Sources: [pkg/models/transaction_template.go:33-60](), [src/models/transaction_template.ts:7-29](), [pkg/api/transaction_templates.go:134-163](), [pkg/models/transaction_template.go:14-17](), [pkg/models/transaction_template.go:23-30](), [pkg/models/transaction_template.go:43-56]()

---

## Scheduled Transaction Creation Process

### Validation and Creation Flow

During the creation of a new transaction template via the backend API `TemplateCreateHandler`, comprehensive validation occurs for the template fields including the scheduled frequency parameters if applicable [pkg/api/transaction_templates.go:111-163]().

Key validation points:
- The transaction type must be valid [pkg/api/transaction_templates.go:129-132]().
- The scheduled frequency type and frequency string must be consistent:
  - If disabled, the frequency string must be empty [pkg/api/transaction_templates.go:140-141]().
  - If enabled, the frequency string must be non-empty [pkg/api/transaction_templates.go:142-144]().
  - For `EVERY_N_DAYS` frequency, the frequency value must be a positive integer, and a start date is mandatory [pkg/api/transaction_templates.go:146-156]().
- A maximum of 10 tags can be associated [pkg/api/transaction_templates.go:165-167]().

Title: "Transaction Template Creation Sequence"

```mermaid
sequenceDiagram
    participant Client as "FrontendUI"
    participant API as "TransactionTemplatesApi"
    participant Svc as "TransactionTemplateService"
    participant DB as "UserDataDB"

    Client->>API: "POST /api/transaction/template/create"
    API->>API: "Validate transaction and schedule fields"
    API->>Svc: "GetMaxDisplayOrder(c, uid, templateType)"
    Svc->>DB: "Query Max display_order record"
    API->>Svc: "CreateTemplate(c, uid, model)"
    Svc->>DB: "Insert transaction_template record"
    API-->>Client: "Return 200 OK with TransactionTemplateInfoResponse"
```

The backend service layer method `CreateTemplate` performs database insertion atomically using transactions to ensure consistency [pkg/services/transaction_templates.go:109-135](). The API layer at `TemplateCreateHandler` performs parameter validations and interacts with the service [pkg/api/transaction_templates.go:111-179]().

### Scheduling Details

The scheduled frequency encodings are used as:
- **Disabled (0)**: No schedule runs. [pkg/models/transaction_template.go:24]()
- **Daily (3)**: Runs every day. [pkg/models/transaction_template.go:27]()
- **Weekly (1)**: Runs on specified weekdays. [pkg/models/transaction_template.go:25]()
- **Monthly (2)**: Runs on specified days of month. [pkg/models/transaction_template.go:26]()
- **Yearly (4)**: Runs on specified month+day pairs. [pkg/models/transaction_template.go:28]()
- **Every N Days (5)**: Runs every N days starting from the defined start date. [pkg/models/transaction_template.go:29]()

Sources: [pkg/api/transaction_templates.go:111-163](), [pkg/services/transaction_templates.go:89-135](), [pkg/models/transaction_template.go:24-29]()

---

## UI Components

### Schedule Frequency Selection Components

To assist users in configuring scheduled templates, specialized UI components are provided:
- **Desktop (`ScheduleFrequencySelect.vue`)**: Presents a two-column selector where the left column selects frequency type and the right column selects specific values per frequency using `v-select` and `v-list` elements [src/components/desktop/ScheduleFrequencySelect.vue:1-85]().
- **Mobile (`ScheduleFrequencySheet.vue`)**: Provides a Framework7 action sheet modal with similar options compacted for mobile UX [src/components/mobile/ScheduleFrequencySheet.vue:1-92]().
- **Shared Logic (`ScheduleFrequencySelectionBase.ts`)**: Encapsulates common computed properties like `allTransactionScheduledFrequencyTypes`, weekdays, month days, month+day combinations, and frequency value parsers [src/components/base/ScheduleFrequencySelectionBase.ts:21-74]().

### Supported Frequency Types in UI:

| Frequency Type               | UI Component Behavior                                  |
|-----------------------------|-------------------------------------------------------|
| Disabled                    | No additional values selectable [src/components/desktop/ScheduleFrequencySelect.vue:28-30]()         |
| Daily                       | No additional values selectable [src/components/desktop/ScheduleFrequencySelect.vue:31-33]()         |
| Every N Days                | Select specific number of days [src/components/desktop/ScheduleFrequencySelect.vue:34-45]()           |
| Weekly                      | Select one or more weekdays [src/components/desktop/ScheduleFrequencySelect.vue:46-57]()              |
| Monthly                     | Select one or more days of month (1-31) [src/components/desktop/ScheduleFrequencySelect.vue:58-69]()  |
| Yearly                      | Select one or more month-day pairs [src/components/desktop/ScheduleFrequencySelect.vue:70-81]()       |

Sources: [src/components/desktop/ScheduleFrequencySelect.vue:1-85](), [src/components/mobile/ScheduleFrequencySheet.vue:1-92](), [src/components/base/ScheduleFrequencySelectionBase.ts:21-74](), [src/components/desktop/ScheduleFrequencySelect.vue:28-30](), [src/components/desktop/ScheduleFrequencySelect.vue:31-33](), [src/components/desktop/ScheduleFrequencySelect.vue:34-45](), [src/components/desktop/ScheduleFrequencySelect.vue:46-57](), [src/components/desktop/ScheduleFrequencySelect.vue:58-69](), [src/components/desktop/ScheduleFrequencySelect.vue:70-81]()

---

## Architecture & Data Flow

This section bridges natural language concepts of the template subsystem directly to code entities across the frontend and backend.

Title: "Template Subsystem Architecture and Code Mapping"

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        StoreConcept["Template State Store"]
        UIComponent["Schedule Frequency Picker"]
        ServiceConcept["Template Business Logic"]
        DatabaseConcept["Template Persistent Store"]
    end

    subgraph CodeEntitySpace
        Store["useTransactionTemplatesStore"]
        CompDesktop["ScheduleFrequencySelect.vue"]
        CompMobile["ScheduleFrequencySheet.vue"]
        BaseLogic["useScheduleFrequencySelectionBase"]
        Svc["TransactionTemplateService"]
        API["TransactionTemplatesApi"]
        DB["UserDataDB"]
    end

    StoreConcept ==> Store
    UIComponent ==> CompDesktop
    UIComponent ==> CompMobile
    ServiceConcept ==> Svc
    DatabaseConcept ==> DB

    CompDesktop --> BaseLogic
    CompMobile --> BaseLogic
    CompDesktop --> Store
    CompMobile --> Store
    Store -- "HTTP POST" --> API
    API --> Svc
    Svc --> DB
```

Title: "Template API Data Flow Diagram"

```mermaid
graph LR
    subgraph Frontend
        Store["useTransactionTemplatesStore"]
        Model["ScheduledTemplateFrequencyType"]
    end

    subgraph BackendAPI
        API["TransactionTemplatesApi"]
        Req["TransactionTemplateCreateRequest"]
    end

    subgraph ServicePersistence
        Svc["TransactionTemplateService"]
        DB["UserDataDB Session"]
    end

    Model --> Store
    Store -- "POST /api/transaction/template/create" --> API
    API --> Req
    API --> Svc
    Svc --> DB
```

Sources: [pkg/api/transaction_templates.go:111-113](), [pkg/services/transaction_templates.go:125-134](), [src/components/desktop/ScheduleFrequencySelect.vue:88-105](), [src/components/mobile/ScheduleFrequencySheet.vue:95-120](), [src/components/base/ScheduleFrequencySelectionBase.ts:21-28]()

---

## Implementation Details

### Backend Service Logic

The `TransactionTemplateService` implements core business operations including list retrieval, creation, hiding, and display order modification:
- **List Templates**: `GetAllTemplatesByUid(c, uid, templateType)` returns templates filtered by type [pkg/services/transaction_templates.go:56-65]().
- **Create Template**: `CreateTemplate(c, template *models.TransactionTemplate)` inserts a new template within an active database transaction [pkg/services/transaction_templates.go:109-135]().
- **Hide Template(s)**: `HideTemplate(c, uid, ids []int64, hidden bool)` updates hidden state bulk-wise [pkg/services/transaction_templates.go:164-188]().
- **Modify Display Order**: `ModifyTemplateDisplayOrders(c, uid, templates []*models.TransactionTemplate)` updates template ordering [pkg/services/transaction_templates.go:190-204]().

The API handler `TransactionTemplatesApi` exposes REST endpoints such as `TemplateListHandler` and `TemplateCreateHandler` that validate requests and invoke corresponding service methods [pkg/api/transaction_templates.go:44-79](), [pkg/api/transaction_templates.go:111-179]().

### Frontend State Management

The store `useTransactionTemplatesStore` holds all transaction templates on the client and manages interactions with the API.

Sources: [pkg/api/transaction_templates.go:21-79](), [pkg/services/transaction_templates.go:56-65](), [pkg/services/transaction_templates.go:109-135](), [pkg/services/transaction_templates.go:164-188](), [pkg/services/transaction_templates.go:190-204](), [pkg/api/transaction_templates.go:111-179]()

---

## References

- `pkg/api/transaction_templates.go`
- `pkg/services/transaction_templates.go`
- `pkg/models/transaction_template.go`
- `src/models/transaction_template.ts`
- `src/components/desktop/ScheduleFrequencySelect.vue`
- `src/components/mobile/ScheduleFrequencySheet.vue`
- `src/components/base/ScheduleFrequencySelectionBase.ts`

Sources: [pkg/api/transaction_templates.go:21-40](), [pkg/services/transaction_templates.go:15-31](), [pkg/models/transaction_template.go:14-17]()

---

