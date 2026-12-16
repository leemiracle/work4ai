<!-- source: DeepWiki mcp.deepwiki.com · repo dingdangdog/cashbook · page 4 Core Features · fetched 2026-11-12 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/css/calendar.css](assets/css/calendar.css)
- [components/datas/CsvFlowTable.vue](components/datas/CsvFlowTable.vue)
- [components/dialog/FlowCustomImport.vue](components/dialog/FlowCustomImport.vue)
- [components/dialog/FlowEditDialog.vue](components/dialog/FlowEditDialog.vue)
- [layouts/admin.vue](layouts/admin.vue)
- [layouts/public.vue](layouts/public.vue)
- [nuxt.config.ts](nuxt.config.ts)
- [pages/calendar/index.client.vue](pages/calendar/index.client.vue)
- [pages/flows/index.client.vue](pages/flows/index.client.vue)
- [pages/login.vue](pages/login.vue)
- [pages/types/index.client.vue](pages/types/index.client.vue)
- [public/csvtemplate.csv](public/csvtemplate.csv)
- [public/logo.png](public/logo.png)
- [server/api/entry/flow/updates.ts](server/api/entry/flow/updates.ts)
- [utils/common.ts](utils/common.ts)
- [utils/flowConvert.ts](utils/flowConvert.ts)
- [utils/model.ts](utils/model.ts)
- [utils/table.ts](utils/table.ts)

</details>



This document provides an overview of the main application features for managing personal finances in the Cashbook system. It covers the core financial management capabilities including transaction management, data import/export, calendar interface, and analytics features.

For detailed information about the administrative features and system management, see [Administration](#5). For advanced functionality including authentication and backup systems, see [Advanced Features](#6).

## Overview

Cashbook provides a comprehensive set of features for personal financial management, organized around the central concept of "flows" (financial transactions). The application supports multiple books (ledgers), various transaction types, and flexible categorization systems.

```mermaid
graph TB
    subgraph "Core Features"
        FLOWS["Flow Management<br/>pages/flows/index.client.vue"]
        CALENDAR["Calendar Interface<br/>pages/calendar/index.client.vue"]
        IMPORT["Data Import/Export<br/>utils/flowConvert.ts"]
        ANALYTICS["Analytics & Reporting<br/>pages/analysis"]
        BOOKS["Book Management<br/>pages/books"]
        TYPES["Type Management<br/>pages/types"]
    end
    
    subgraph "Data Layer"
        FLOW_TABLE["Flow Table<br/>Prisma Schema"]
        BOOK_TABLE["Book Table<br/>Prisma Schema"]
        TYPE_TABLE["TypeRelation Table<br/>Prisma Schema"]
    end
    
    subgraph "Supporting Features"
        AUTO_MERGE["Auto-merge<br/>FlowAutoMergeDialog"]
        AUTO_DEDUP["Auto-deduplication<br/>FlowAutoDeduplicationDialog"]
        BATCH_OPS["Batch Operations<br/>updates.ts API"]
    end
    
    FLOWS --> FLOW_TABLE
    CALENDAR --> FLOW_TABLE
    BOOKS --> BOOK_TABLE
    TYPES --> TYPE_TABLE
    IMPORT --> FLOW_TABLE
    
    FLOWS --> AUTO_MERGE
    FLOWS --> AUTO_DEDUP
    FLOWS --> BATCH_OPS
    
    CALENDAR --> ANALYTICS
    FLOWS --> ANALYTICS
```

Sources: [layouts/public.vue:53-102](), [pages/flows/index.client.vue:1-594](), [pages/calendar/index.client.vue:1-538]()

## Flow Management System

The flow management system is the core of Cashbook, handling all financial transaction operations. A "flow" represents any financial transaction including income, expenses, and non-accounting transfers.

### Transaction CRUD Operations

The primary interface for managing flows is provided through `FlowEditDialog` component and the flows index page:

```mermaid
graph LR
    subgraph "Flow Management Interface"
        FLOWS_PAGE["pages/flows/index.client.vue"]
        EDIT_DIALOG["FlowEditDialog.vue"]
        INVOICE_DIALOG["FlowEditInvoiceDialog.vue"]
    end
    
    subgraph "API Endpoints"
        ADD_API["api/entry/flow/add"]
        UPDATE_API["api/entry/flow/update"]
        DELETE_API["api/entry/flow/del"]
        PAGE_API["api/entry/flow/page"]
        UPDATES_API["api/entry/flow/updates"]
    end
    
    subgraph "Flow Properties"
        DAY["day: Date"]
        FLOW_TYPE["flowType: Income/Expense/NotCounted"]
        INDUSTRY_TYPE["industryType: Category"]
        PAY_TYPE["payType: PaymentMethod"]
        MONEY["money: Amount"]
        NAME["name: Description"]
        ATTRIBUTION["attribution: Owner"]
        INVOICE["invoice: Receipt Images"]
    end
    
    FLOWS_PAGE --> ADD_API
    FLOWS_PAGE --> UPDATE_API
    FLOWS_PAGE --> DELETE_API
    FLOWS_PAGE --> PAGE_API
    FLOWS_PAGE --> UPDATES_API
    
    EDIT_DIALOG --> ADD_API
    EDIT_DIALOG --> UPDATE_API
    
    ADD_API --> FLOW_PROPERTIES[Flow Properties]
    UPDATE_API --> FLOW_PROPERTIES
    
    FLOW_PROPERTIES --> DAY
    FLOW_PROPERTIES --> FLOW_TYPE
    FLOW_PROPERTIES --> INDUSTRY_TYPE
    FLOW_PROPERTIES --> PAY_TYPE
    FLOW_PROPERTIES --> MONEY
    FLOW_PROPERTIES --> NAME
    FLOW_PROPERTIES --> ATTRIBUTION
    FLOW_PROPERTIES --> INVOICE
```

Key flow properties and their purposes:

| Property | Type | Purpose |
|----------|------|---------|
| `day` | String (YYYY-MM-DD) | Transaction date |
| `flowType` | String | "收入", "支出", "不计收支" |
| `industryType` | String | Expense/income category |
| `payType` | String | Payment/receipt method |
| `money` | Number | Transaction amount |
| `attribution` | String | Owner/person responsible |
| `invoice` | String | Comma-separated image filenames |

Sources: [components/dialog/FlowEditDialog.vue:177-360](), [utils/table.ts:32-47](), [pages/flows/index.client.vue:974-990]()

### Filtering and Search

The flows page provides comprehensive filtering capabilities through a drawer interface:

- Date range filtering with `v-date-input` components
- Flow type selection (Income/Expense/Not Counted)
- Industry type and payment type with autocomplete
- Name and description text search
- Attribution (owner) filtering

Sources: [pages/flows/index.client.vue:150-328](), [pages/flows/index.client.vue:628-631]()

### Batch Operations

The application supports batch operations on selected flows:

- **Batch Delete**: Remove multiple flows simultaneously via `api/entry/flow/dels`
- **Batch Type Update**: Change flow types, industry types, payment types, or attribution for multiple flows via `api/entry/flow/updates`
- **Auto-merge**: Automatic balance reconciliation through `FlowAutoMergeDialog`
- **Auto-deduplication**: Duplicate detection and removal through `FlowAutoDeduplicationDialog`

Sources: [pages/flows/index.client.vue:882-972](), [server/api/entry/flow/updates.ts:1-35]()

## Data Import and Export System

Cashbook supports importing financial data from multiple sources and exporting data for backup or migration purposes.

### CSV Import from Financial Platforms

The system supports CSV imports from major Chinese financial platforms through specialized converters:

```mermaid
graph TD
    subgraph "Import Sources"
        ALIPAY["Alipay CSV<br/>GB2312 Encoding<br/>Header Row 25"]
        WECHAT["WeChat CSV<br/>UTF-8 Encoding<br/>Header Row 17"]
        JD["JD Finance CSV<br/>UTF-8 Encoding<br/>Header Row 22"]
        TEMPLATE["Template CSV<br/>Custom Format"]
    end
    
    subgraph "Conversion Functions"
        ALIPAY_CONV["alipayConvert()<br/>flowConvert.ts:49-63"]
        WECHAT_CONV["wxpayConvert()<br/>flowConvert.ts:77-96"]
        JD_CONV["jdFinanceConvert()<br/>flowConvert.ts:103-129"]
        TEMPLATE_CONV["templateConvert()<br/>flowConvert.ts:28-42"]
    end
    
    subgraph "Type Mapping"
        TYPE_CONVERT["typeConvert()<br/>flowConvert.ts:65-70"]
        TYPE_RELATIONS["TypeRelation Store<br/>typeRelationStore"]
    end
    
    subgraph "Processing Pipeline"
        XLSX_PARSE["XLSX.read()<br/>File Parsing"]
        DATA_PREVIEW["CsvFlowTable.vue<br/>Data Preview"]
        BATCH_IMPORT["api/entry/flow/imports<br/>Batch Insert"]
    end
    
    ALIPAY --> ALIPAY_CONV
    WECHAT --> WECHAT_CONV
    JD --> JD_CONV
    TEMPLATE --> TEMPLATE_CONV
    
    ALIPAY_CONV --> TYPE_CONVERT
    WECHAT_CONV --> TYPE_CONVERT
    JD_CONV --> TYPE_CONVERT
    
    TYPE_CONVERT --> TYPE_RELATIONS
    
    ALIPAY_CONV --> XLSX_PARSE
    WECHAT_CONV --> XLSX_PARSE
    JD_CONV --> XLSX_PARSE
    TEMPLATE_CONV --> XLSX_PARSE
    
    XLSX_PARSE --> DATA_PREVIEW
    DATA_PREVIEW --> BATCH_IMPORT
```

Each platform has specific handling requirements:

- **Alipay**: GB2312 encoding, header on row 25, automatic type conversion
- **WeChat**: UTF-8 encoding, header on row 17, handles "不计收支" transactions
- **JD Finance**: UTF-8 encoding, header on row 22, special amount parsing for refunds

Sources: [utils/flowConvert.ts:1-129](), [pages/flows/index.client.vue:1076-1210]()

### Custom Import System

The `FlowCustomImportDialog` provides a flexible import system for arbitrary CSV/Excel files:

1. **File Configuration**: Format, encoding, and header row specification
2. **Field Mapping**: Map source columns to target flow properties
3. **Data Preview**: Review converted data before import
4. **Batch Import**: Process all records with validation

Sources: [components/dialog/FlowCustomImport.vue:1-640]()

### Export Capabilities

- **JSON Export**: Complete flow data export via `exportFlows()` function
- **CSV Template**: Download standard template for manual data entry
- **Image Exclusion**: Exports exclude receipt images for file size management

Sources: [pages/flows/index.client.vue:991-1015](), [utils/fileUtils.ts]()

## Calendar Interface

The calendar interface provides a visual month-by-month view of financial data with interactive capabilities.

### Calendar Data Display

```mermaid
graph TB
    subgraph "Calendar Components"
        CALENDAR_PAGE["pages/calendar/index.client.vue"]
        V_CALENDAR["v-calendar<br/>Vuetify Labs Component"]
        MONTHLY_SUMMARY["Monthly Summary Cards"]
        DAILY_EVENTS["Daily Flow Events"]
    end
    
    subgraph "Data Processing"
        DAILY_API["daily()<br/>utils/apis.ts"]
        EVENT_PROCESSING["Event Processing<br/>initQuery()"]
        DATE_CONVERSION["dayToMonth()<br/>Date Formatting"]
    end
    
    subgraph "Event Types"
        INCOME_CHIP["Income Chips<br/>Green Styling"]
        EXPENSE_CHIP["Expense Chips<br/>Amount-based Colors"]
        ADD_BUTTON["Add Flow Buttons<br/>Per Day"]
    end
    
    subgraph "Interaction Features"
        FLOW_DIALOG["FlowEditDialog<br/>Quick Add"]
        FLOW_TABLE["Flow Table Dialog<br/>Day Details"]
        MONTH_ANALYSIS["Monthly Analysis<br/>DatasMonthAnalysis"]
    end
    
    CALENDAR_PAGE --> V_CALENDAR
    CALENDAR_PAGE --> DAILY_API
    DAILY_API --> EVENT_PROCESSING
    EVENT_PROCESSING --> DATE_CONVERSION
    
    EVENT_PROCESSING --> INCOME_CHIP
    EVENT_PROCESSING --> EXPENSE_CHIP
    EVENT_PROCESSING --> ADD_BUTTON
    
    V_CALENDAR --> FLOW_DIALOG
    V_CALENDAR --> FLOW_TABLE
    CALENDAR_PAGE --> MONTH_ANALYSIS
```

### Calendar Features

- **Monthly Navigation**: Previous/next month navigation with automatic data refresh
- **Daily Summaries**: Color-coded chips showing daily income and expense totals
- **Quick Actions**: Add flow buttons on each day for rapid data entry
- **Monthly Totals**: Header summary showing total income, expenses, and balance
- **Interactive Drilling**: Click on days or amounts to view detailed flow tables

The calendar uses a sophisticated styling system with amount-based color coding:

| Amount Range | Class | Color Scheme |
|--------------|-------|--------------|
| ≥ ¥1000 | `thousand-flow` | Red (high expense) |
| ≥ ¥500 | `five-hundred-flow` | Purple (medium expense) |
| > ¥0 | `have-flow` | Orange (normal expense) |
| Income | `have-in` | Green (income) |

Sources: [pages/calendar/index.client.vue:1-538](), [assets/css/calendar.css:1-249]()

## Type Management and Categorization

The application provides flexible categorization through industry types (expense/income categories) and payment types (payment methods).

### Dynamic Type System

Types are dynamically loaded based on flow type selection, with separate categories for:

- **Expense Types**: Shopping, dining, transportation, etc.
- **Income Types**: Salary, bonuses, investment returns, etc.
- **Payment Types**: Alipay, WeChat, bank cards, cash, etc.

### Type Conversion and Mapping

The `TypeRelation` system enables automatic type conversion during imports:

```mermaid
graph LR
    subgraph "Type Conversion System"
        SOURCE_TYPE["Source Type<br/>(From CSV)"]
        TYPE_RELATION["TypeRelation Table<br/>source -> target mapping"]
        TARGET_TYPE["Target Type<br/>(Standardized)"]
        TYPE_CONVERT["typeConvert()<br/>flowConvert.ts:65-70"]
    end
    
    subgraph "Management Interface"
        TYPES_PAGE["pages/types/index.client.vue"]
        TYPE_DIALOG["Type Edit Dialog"]
        BATCH_CONVERT["Historical Data Mapping"]
    end
    
    SOURCE_TYPE --> TYPE_CONVERT
    TYPE_CONVERT --> TYPE_RELATION
    TYPE_RELATION --> TARGET_TYPE
    
    TYPES_PAGE --> TYPE_DIALOG
    TYPES_PAGE --> BATCH_CONVERT
    TYPE_DIALOG --> TYPE_RELATION
```

Sources: [utils/flowConvert.ts:65-70](), [pages/types/index.client.vue:1-275](), [utils/table.ts:75-81]()

## Receipt Management

The application supports receipt image management for financial record keeping:

- **Image Upload**: Attach receipt images to flow records
- **Multiple Images**: Support for multiple images per transaction
- **Image Preview**: Full-screen image viewing with keyboard navigation
- **File Storage**: Images stored in server file system with URL generation

The receipt system integrates with the flow editing interface through `FlowEditInvoiceDialog` component.

Sources: [pages/flows/index.client.vue:774-818](), [components/dialog/FlowEditInvoiceDialog.vue]()

---

