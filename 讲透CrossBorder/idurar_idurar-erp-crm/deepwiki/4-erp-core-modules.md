<!-- source: DeepWiki mcp.deepwiki.com · repo idurar/idurar-erp-crm · page 4 ERP Core Modules · fetched 2026-11-17 -->

# ERP Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [frontend/src/pages/Dashboard.jsx](frontend/src/pages/Dashboard.jsx)
- [frontend/src/redux/erp/reducer.js](frontend/src/redux/erp/reducer.js)
- [image.png](image.png)

</details>



This document provides a comprehensive overview of the core Enterprise Resource Planning (ERP) modules within the IDURAR ERP/CRM system. It covers the architecture, functionality, and interactions of the primary business operation modules that form the backbone of the system.

For information about frontend architecture and design patterns, see [Frontend Architecture](#2). For details on the backend API architecture, see [Backend Architecture](#3).

## Module Architecture Overview

The IDURAR ERP/CRM system is built around a set of core functional modules that handle different aspects of business operations. These modules follow a consistent architectural pattern and integrate with each other through a unified data model and state management system.

```mermaid
flowchart TD
    subgraph "ERP Core Modules"
        Dashboard["Dashboard Module"]
        Invoice["Invoice Management Module"]
        Quote["Quote Management Module"]
        Payment["Payment Processing Module"]
        Customer["Customer Management Module"]
        Settings["Settings and Configuration Module"]
    end

    subgraph "Frontend Infrastructure"
        Redux["Redux Store"]
        APIClient["API Client Layer"]
        Router["Router System"]
    end

    subgraph "Backend Services"
        Controllers["Controllers"]
        Models["Mongoose Models"]
        PDFGenerator["PDF Generation Service"]
        EmailService["Email Service"]
    end

    Dashboard --> Redux
    Invoice --> Redux
    Quote --> Redux
    Payment --> Redux
    Customer --> Redux
    Settings --> Redux
    
    Redux --> APIClient
    APIClient --> Controllers
    Controllers --> Models
    Controllers --> PDFGenerator
    Controllers --> EmailService

    Router --> Dashboard
    Router --> Invoice
    Router --> Quote
    Router --> Payment
    Router --> Customer
    Router --> Settings
```

Sources:
- [frontend/src/redux/erp/reducer.js]()
- [frontend/src/pages/Dashboard.jsx]()
- [README.md:44-50]()

## Module Implementation Pattern

Each ERP module in IDURAR follows a common implementation pattern that promotes consistency and reusability. The modules are implemented using a layered architecture with clear separation of concerns.

```mermaid
flowchart TB
    subgraph "Module Structure"
        direction TB
        ModulePage["Module Page Component"]
        ModuleUI["UI Components"]
        ModuleForm["Form Components"]
        ModuleList["List Components"]
        ModuleDetail["Detail Components"]
    end

    subgraph "State Management"
        direction TB
        Actions["Redux Actions"]
        Reducers["Redux Reducers"]
        Selectors["Redux Selectors"]
    end

    subgraph "API Integration"
        direction TB
        APIRequests["API Requests"]
        APIHandlers["Response Handlers"]
        ErrorHandlers["Error Handlers"]
    end

    ModulePage --> ModuleUI
    ModuleUI --> ModuleForm
    ModuleUI --> ModuleList
    ModuleUI --> ModuleDetail
    
    ModulePage --> Actions
    Actions --> APIRequests
    APIRequests --> APIHandlers
    APIRequests --> ErrorHandlers
    
    Actions --> Reducers
    Reducers --> Selectors
    Selectors --> ModulePage
```

Sources:
- [frontend/src/redux/erp/reducer.js:1-130]()
- [frontend/src/pages/Dashboard.jsx:1-5]()

## Core ERP Modules

### Dashboard Module

The Dashboard Module serves as the central hub for the ERP system, providing an overview of key performance indicators (KPIs), recent activities, and quick access to other modules.

#### Key Components

- KPI Cards - Display summary data for invoices, payments, quotes, and customers
- Recent Activity Feed - Shows latest transactions and system activities
- Quick Action Buttons - Provides fast access to common operations

#### Technical Implementation

The Dashboard Module aggregates data from other modules using Redux state management and displays it in a unified interface. It makes API calls to fetch summary data and recent activities.

Sources:
- [frontend/src/pages/Dashboard.jsx:1-5]()
- [frontend/src/apps/IdurarOs.jsx:11]()

### Invoice Management Module

The Invoice Management Module handles the creation, management, and tracking of invoices. It provides functionality for generating, editing, and sending invoices to customers, as well as tracking payment status.

#### Key Features

- Invoice Creation - Create new invoices with line items, taxes, and totals
- Invoice Listing - View and filter existing invoices
- Invoice Detail View - View detailed information about a specific invoice
- PDF Generation - Generate PDF versions of invoices
- Email Sending - Send invoices to customers via email
- Payment Tracking - Track payment status of invoices

#### Invoice Workflow

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: Send to Customer
    Sent --> PartiallyPaid: Partial Payment
    Sent --> Paid: Full Payment
    PartiallyPaid --> Paid: Remaining Payment
    Paid --> [*]
```

Sources:
- [README.md:44-46]()
- [frontend/src/redux/erp/reducer.js:44-49]()

### Quote Management Module

The Quote Management Module provides functionality for creating, managing, and converting quotes (proposals) to customers. It shares many components with the Invoice Management Module but focuses on the pre-sale phase.

#### Key Features

- Quote Creation - Create new quotes with line items, taxes, and totals
- Quote Listing - View and filter existing quotes
- Quote Detail View - View detailed information about a specific quote
- Quote to Invoice Conversion - Convert accepted quotes to invoices
- PDF Generation - Generate PDF versions of quotes
- Email Sending - Send quotes to customers via email

#### Quote Workflow

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Sent: Send to Customer
    Sent --> Accepted: Customer Accepts
    Sent --> Rejected: Customer Rejects
    Accepted --> Converted: Convert to Invoice
    Rejected --> [*]
    Converted --> [*]
```

Sources:
- [README.md:47-48]()
- [frontend/src/redux/erp/reducer.js:20-37]()

### Payment Processing Module

The Payment Processing Module handles recording and tracking payments made against invoices. It provides functionality for registering payments, generating receipts, and updating invoice payment status.

#### Key Features

- Payment Recording - Record payments made against invoices
- Payment Listing - View and filter payment records
- Payment Receipt Generation - Generate receipts for payments
- Invoice Status Updates - Automatically update invoice status based on payments

#### Payment Flow

```mermaid
flowchart LR
    RecordPayment["Record Payment"] --> UpdateInvoice["Update Invoice Status"]
    UpdateInvoice --> GenerateReceipt["Generate Receipt"]
    GenerateReceipt --> NotifyCustomer["Notify Customer"]
```

Sources:
- [README.md:45-46]()
- [frontend/src/redux/erp/reducer.js:44-49]()

### Customer Management Module

The Customer Management Module provides functionality for managing customer information, contacts, and transaction history. It serves as a central repository for customer data used by other modules.

#### Key Features

- Customer Creation - Add new customers with contact details
- Customer Listing - View and filter customer records
- Customer Detail View - View detailed information about a specific customer
- Transaction History - View all transactions associated with a customer
- Contact Management - Manage multiple contacts for a customer

#### Customer Data Model

```mermaid
erDiagram
    CUSTOMER {
        string name
        string email
        string phone
        string address
        date createdAt
    }
    CONTACT {
        string name
        string email
        string phone
        string position
    }
    TRANSACTION {
        string type
        date date
        number amount
        string status
    }
    
    CUSTOMER ||--o{ CONTACT : "has"
    CUSTOMER ||--o{ TRANSACTION : "has"
    TRANSACTION ||--o| INVOICE : "may reference"
    TRANSACTION ||--o| QUOTE : "may reference"
    TRANSACTION ||--o| PAYMENT : "may reference"
```

Sources:
- [README.md:50-51]()

### Settings and Configuration Module

The Settings and Configuration Module provides functionality for managing system-wide settings, user preferences, and customization options. It affects the behavior and appearance of other modules.

#### Key Features

- Company Information - Manage company details shown on documents
- Currency Settings - Configure currency display and calculation options
- Tax Settings - Configure tax rates and calculation methods
- Email Templates - Customize templates for email communications
- User Preferences - Configure user-specific settings

Sources:
- [frontend/src/redux/erp/reducer.js:55-61]()

## Module Data Flow

The ERP modules interact through a unified data flow pattern, leveraging Redux for state management and a standardized API communication protocol.

```mermaid
sequenceDiagram
    participant UI as "Module UI Components"
    participant Redux as "Redux Store"
    participant API as "API Client"
    participant Backend as "Backend Services"
    participant DB as "MongoDB"
    
    UI->>Redux: Dispatch Action
    Redux->>API: Make API Request
    API->>Backend: HTTP Request
    Backend->>DB: Query/Update Data
    DB->>Backend: Return Data
    Backend->>API: HTTP Response
    API->>Redux: Update State
    Redux->>UI: Re-render with New Data
```

### State Management Structure

Each module's state in the Redux store follows a consistent structure with standardized properties for managing CRUD operations:

```
moduleState: {
  list: {
    result: { items: [], pagination: {} },
    isLoading: false,
    isSuccess: false
  },
  create: {
    result: null,
    current: null,
    isLoading: false,
    isSuccess: false
  },
  update: {
    result: null,
    current: null,
    isLoading: false,
    isSuccess: false
  },
  delete: {
    result: null,
    current: null,
    isLoading: false,
    isSuccess: false
  },
  read: {
    result: null,
    current: null,
    isLoading: false,
    isSuccess: false
  }
}
```

This standardized state structure enables consistent handling of data operations across all modules.

Sources:
- [frontend/src/redux/erp/reducer.js:4-67]()

## Module Integration Points

The ERP modules integrate with each other through several key touchpoints:

1. **Data References** - Modules reference data from other modules (e.g., invoices reference customers)
2. **Workflow Transitions** - Actions in one module can trigger state changes in another (e.g., payments update invoice status)
3. **Shared Components** - Modules reuse common UI components and functionality
4. **Unified Navigation** - The system provides a centralized navigation framework to move between modules

```mermaid
flowchart TD
    Dashboard["Dashboard Module"] --"Overview Data"--> Invoice["Invoice Module"]
    Dashboard --"Overview Data"--> Quote["Quote Module"]
    Dashboard --"Overview Data"--> Payment["Payment Module"]
    Dashboard --"Overview Data"--> Customer["Customer Module"]
    
    Quote --"Convert to Invoice"--> Invoice
    Invoice --"Record Payment"--> Payment
    Customer --"Customer Data"--> Invoice
    Customer --"Customer Data"--> Quote
    Payment --"Update Status"--> Invoice
```

Sources:
- [frontend/src/redux/erp/reducer.js:1-130]()
- [frontend/src/pages/Dashboard.jsx:1-5]()
- [README.md:44-51]()

## Extensibility

The modular architecture of the IDURAR ERP/CRM system allows for extending existing modules or adding new ones by following the established patterns. Each module follows a consistent structure that can be replicated for new functionality.

For more information on adding new features or customizing the system, see [Adding New Features](#6.1).

Sources:
- [README.md:95-96]()

---

