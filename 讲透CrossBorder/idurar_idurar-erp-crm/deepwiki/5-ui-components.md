<!-- source: DeepWiki mcp.deepwiki.com · repo idurar/idurar-erp-crm · page 5 UI Components · fetched 2026-11-17 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/CreateForm/index.jsx](frontend/src/components/CreateForm/index.jsx)
- [frontend/src/components/CrudModal/index.jsx](frontend/src/components/CrudModal/index.jsx)
- [frontend/src/components/DeleteModal/index.jsx](frontend/src/components/DeleteModal/index.jsx)
- [frontend/src/components/SelectAsync/index.jsx](frontend/src/components/SelectAsync/index.jsx)
- [frontend/src/components/SelectTag/index.jsx](frontend/src/components/SelectTag/index.jsx)
- [frontend/src/components/SidePanel/index.jsx](frontend/src/components/SidePanel/index.jsx)
- [frontend/src/components/UpdateForm/index.jsx](frontend/src/components/UpdateForm/index.jsx)
- [frontend/src/modules/ErpPanelModule/DeleteItem.jsx](frontend/src/modules/ErpPanelModule/DeleteItem.jsx)
- [frontend/src/modules/ErpPanelModule/ReadItem.jsx](frontend/src/modules/ErpPanelModule/ReadItem.jsx)
- [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](frontend/src/modules/ErpPanelModule/UpdateItem.jsx)
- [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx](frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx)
- [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx](frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx)
- [frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx](frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx)
- [frontend/src/modules/ProfileModule/components/PasswordModal.jsx](frontend/src/modules/ProfileModule/components/PasswordModal.jsx)
- [frontend/src/pages/Invoice/index.jsx](frontend/src/pages/Invoice/index.jsx)
- [frontend/src/pages/Quote/index.jsx](frontend/src/pages/Quote/index.jsx)
- [frontend/src/request/errorHandler.js](frontend/src/request/errorHandler.js)
- [frontend/src/request/request.js](frontend/src/request/request.js)
- [frontend/src/utils/helpers.js](frontend/src/utils/helpers.js)

</details>



The IDURAR ERP/CRM system uses a comprehensive set of reusable UI components to maintain consistency across the application while enabling rapid development. This page documents the main UI components, their structure, and how they interact to create the overall user interface.

For information about the state management behind these components, see [State Management](#2.3).

## Overview of UI Component Architecture

The UI components in IDURAR are built primarily using Ant Design (antd) as the underlying component library, with custom components layered on top to provide business functionality. The architecture follows a modular approach where specialized components are composed into feature-specific modules.

```mermaid
graph TD
    subgraph "Component Categories"
        CoreComponents["Core UI Components"]
        FormComponents["Form Components"]
        DataDisplayComponents["Data Display Components"]
        LayoutComponents["Layout Components"]
        NotificationComponents["Notification Components"]
    end

    subgraph "Feature Modules"
        ERP["ERP Panel Modules"]
        Invoice["Invoice Module"]
        Quote["Quote Module"]
        Payment["Payment Module"]
        Profile["Profile Module"]
    end
    
    CoreComponents --> FormComponents
    CoreComponents --> DataDisplayComponents
    CoreComponents --> LayoutComponents
    CoreComponents --> NotificationComponents
    
    FormComponents --> ERP
    FormComponents --> Invoice
    FormComponents --> Quote
    FormComponents --> Payment
    FormComponents --> Profile
    
    DataDisplayComponents --> ERP
    DataDisplayComponents --> Invoice
    DataDisplayComponents --> Quote
    DataDisplayComponents --> Payment
    
    LayoutComponents --> ERP
    LayoutComponents --> Invoice
    LayoutComponents --> Quote
    LayoutComponents --> Payment
    
    NotificationComponents --> ERP
    NotificationComponents --> Invoice
    NotificationComponents --> Quote
    NotificationComponents --> Payment
```

Sources: [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](), [frontend/src/pages/Invoice/index.jsx](), [frontend/src/components/SelectAsync/index.jsx](), [frontend/src/pages/Quote/index.jsx]()

## Core Component Types

### Form Components

Form components handle data input, validation, and submission. They are built on top of Ant Design's Form components with additional business logic.

#### CreateForm

A reusable form for creating new entities, handling form submission and success states.

```mermaid
sequenceDiagram
    participant User
    participant CreateForm as "CreateForm"
    participant Redux as "Redux Store"
    participant API as "API Layer"
    
    User->>CreateForm: Fill form data
    User->>CreateForm: Submit form
    CreateForm->>Redux: Dispatch crud.create
    Redux->>API: POST request
    API->>Redux: Response
    Redux->>CreateForm: Update state
    CreateForm->>CreateForm: Reset form on success
    CreateForm->>Redux: Dispatch crud.list to refresh
```

Sources: [frontend/src/components/CreateForm/index.jsx]()

#### UpdateForm

Similar to CreateForm but for updating existing entities. It pre-populates the form with existing data.

```mermaid
sequenceDiagram
    participant User
    participant UpdateForm as "UpdateForm"
    participant Redux as "Redux Store"
    participant API as "API Layer"
    
    Redux->>UpdateForm: Populate form with current data
    User->>UpdateForm: Modify data
    User->>UpdateForm: Submit form
    UpdateForm->>Redux: Dispatch crud.update
    Redux->>API: PATCH request
    API->>Redux: Response
    Redux->>UpdateForm: Update state
    UpdateForm->>UpdateForm: Reset form on success
    UpdateForm->>Redux: Dispatch crud.list to refresh
```

Sources: [frontend/src/components/UpdateForm/index.jsx](), [frontend/src/modules/ErpPanelModule/UpdateItem.jsx]()

#### SelectAsync

A dropdown select component that loads options asynchronously from the server.

```mermaid
sequenceDiagram
    participant Component
    participant SelectAsync as "SelectAsync"
    participant Redux as "Redux Store"
    participant API as "API Layer"
    
    Component->>SelectAsync: Initialize with entity and display options
    SelectAsync->>API: Request list data
    API->>SelectAsync: Return options
    SelectAsync->>SelectAsync: Format options
    Component->>SelectAsync: User selects option
    SelectAsync->>Component: Return selected value
```

Sources: [frontend/src/components/SelectAsync/index.jsx]()

### Data Display Components

Components that render data in various formats for viewing.

#### ReadItem

Displays detailed information about an entity in a structured format with actions.

```mermaid
graph TD
    ReadItem["ReadItem Component"]
    PageHeader["PageHeader (antd)"]
    Descriptions["Descriptions (antd)"]
    Row["Row (antd)"]
    Col["Col (antd)"]
    
    ReadItem --> PageHeader
    ReadItem --> Descriptions
    ReadItem --> Row
    Row --> Col
    
    subgraph "Actions"
        Close["Close Button"]
        PDF["Download PDF"]
        Email["Send by Email"]
        Edit["Edit"]
        Convert["Convert (conditional)"]
    end
    
    PageHeader --> Actions
```

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx](), [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx]()

#### DataTable Configuration

While not a direct component, the DataTable configuration pattern is consistently used across the application to define table columns with formatting.

```javascript
// Example of DataTable column configuration
const dataTableColumns = [
  {
    title: translate('Number'),
    dataIndex: 'number',
  },
  {
    title: translate('Client'),
    dataIndex: ['client', 'name'],
  },
  {
    title: translate('Total'),
    dataIndex: 'total',
    render: (total, record) => moneyFormatter({ amount: total, currency_code: record.currency }),
  },
];
```

Sources: [frontend/src/pages/Invoice/index.jsx](), [frontend/src/pages/Quote/index.jsx]()

### Layout Components

Components that manage the layout and structure of the application.

#### SidePanel

A sliding panel that appears from the right side of the screen, typically used for forms and detail views.

```mermaid
graph TD
    SidePanel["SidePanel"]
    Drawer["Drawer (antd)"]
    CollapseBox["CollapseBox"]
    TopContent["topContent (prop)"]
    BottomContent["bottomContent (prop)"]
    FixHeaderPanel["fixHeaderPanel (prop)"]
    
    SidePanel --> Drawer
    Drawer --> FixHeaderPanel
    Drawer --> CollapseBox
    CollapseBox --> TopContent
    CollapseBox --> BottomContent
```

Sources: [frontend/src/components/SidePanel/index.jsx]()

### Dialog Components

Modal dialogs for user interactions such as confirmations, data entry, and notifications.

#### DeleteModal

A confirmation dialog for deleting entities.

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant DeleteModal as "DeleteModal"
    participant Redux as "Redux Store"
    participant API as "API Layer"
    
    Component->>DeleteModal: Open with entity data
    DeleteModal->>User: Show confirmation
    User->>DeleteModal: Confirm delete
    DeleteModal->>Redux: Dispatch crud.delete
    Redux->>API: DELETE request
    API->>Redux: Response
    Redux->>DeleteModal: Update state
    DeleteModal->>DeleteModal: Close on success
    DeleteModal->>Redux: Dispatch crud.list to refresh
```

Sources: [frontend/src/components/DeleteModal/index.jsx](), [frontend/src/modules/ErpPanelModule/DeleteItem.jsx]()

#### PasswordModal

A modal for updating user passwords with validation.

```mermaid
graph TD
    PasswordModal["PasswordModal"]
    Modal["Modal (antd)"]
    Form["Form (antd)"]
    PasswordInput["Input.Password (antd)"]
    ConfirmInput["Input.Password (antd)"]
    
    PasswordModal --> Modal
    Modal --> Form
    Form --> PasswordInput
    Form --> ConfirmInput
```

Sources: [frontend/src/modules/ProfileModule/components/PasswordModal.jsx]()

## Common UI Patterns

### CRUD Operation Pattern

Each entity type (Invoice, Quote, Payment, etc.) follows a consistent CRUD (Create, Read, Update, Delete) UI pattern.

```mermaid
graph TD
    EntityPage["Entity Page (e.g. Invoice)"]
    
    subgraph "List View"
        DataTable["DataTable"]
        FilterForm["FilterForm"]
        SearchForm["SearchForm"]
    end
    
    subgraph "Detail View"
        ReadItem["ReadItem"]
        UpdateItem["UpdateItem"]
        DeleteModal["DeleteModal"]
    end
    
    subgraph "Create/Edit View"
        CreateForm["CreateForm"]
        UpdateForm["UpdateForm"]
        SidePanel["SidePanel"]
    end
    
    EntityPage --> ListView
    ListView --> DetailView
    DetailView --> CreateEditView
    
    DataTable -- "Click row" --> ReadItem
    ReadItem -- "Edit button" --> UpdateItem
    ReadItem -- "Delete button" --> DeleteModal
    
    FilterForm -- "Filter results" --> DataTable
    SearchForm -- "Search results" --> DataTable
    
    CreateForm -- "Submit" --> DataTable
    UpdateForm -- "Submit" --> ReadItem
```

Sources: [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](), [frontend/src/modules/ErpPanelModule/ReadItem.jsx](), [frontend/src/components/DeleteModal/index.jsx](), [frontend/src/components/CreateForm/index.jsx](), [frontend/src/components/UpdateForm/index.jsx]()

### ERP Module UI Structure

ERP modules (Invoice, Quote, Payment) share a common UI structure with specialized components for each entity type.

```mermaid
graph TD
    ERPModule["ERP Module (e.g. InvoiceModule)"]
    
    subgraph "Components"
        DataTableModule["DataTableModule"]
        CreateItemModule["CreateItemModule"]
        ReadItemModule["ReadItemModule"]
        UpdateItemModule["UpdateItemModule"]
        RecordPaymentModule["RecordPaymentModule (Invoice only)"]
    end
    
    ERPModule --> Components
    
    DataTableModule --> ReadItemModule
    ReadItemModule --> UpdateItemModule
    ReadItemModule --> CreateItemModule
    ReadItemModule --> RecordPaymentModule
```

Sources: [frontend/src/pages/Invoice/index.jsx](), [frontend/src/pages/Quote/index.jsx](), [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx](), [frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx]()

## Component Communication

### Redux Integration

UI components communicate with the backend API and with each other primarily through Redux actions and selectors.

```mermaid
graph LR
    subgraph "UI Components"
        Forms["Form Components"]
        DataDisplay["Data Display Components"]
        Dialogs["Dialog Components"]
    end
    
    subgraph "Redux"
        Actions["Actions"]
        Reducers["Reducers"]
        Selectors["Selectors"]
        Store["Store"]
    end
    
    subgraph "API Layer"
        Request["request.js"]
        ErrorHandler["errorHandler.js"]
        SuccessHandler["successHandler.js"]
    end
    
    Forms -- "dispatch" --> Actions
    DataDisplay -- "dispatch" --> Actions
    Dialogs -- "dispatch" --> Actions
    
    Actions --> Request
    Request --> ErrorHandler
    Request --> SuccessHandler
    
    ErrorHandler -- "Notifications" --> UI
    SuccessHandler -- "Notifications" --> UI
    
    Request --> Reducers
    Reducers --> Store
    
    Store -- "useSelector" --> Forms
    Store -- "useSelector" --> DataDisplay
    Store -- "useSelector" --> Dialogs
```

Sources: [frontend/src/request/request.js](), [frontend/src/request/errorHandler.js]()

### Context API Usage

For UI-specific state that doesn't need to be in Redux, the application uses React Context.

```mermaid
graph TD
    subgraph "Context Providers"
        CrudContext["CrudContext"]
        AppContext["AppContext"]
        ProfileContext["ProfileContext"]
        ErpContext["ErpContext"]
    end
    
    subgraph "UI Components"
        SidePanel["SidePanel"]
        DeleteModal["DeleteModal"]
        Forms["Form Components"]
        ProfileComponents["Profile Components"]
        ErpComponents["ERP Components"]
    end
    
    CrudContext -- "provides state" --> SidePanel
    CrudContext -- "provides state" --> DeleteModal
    CrudContext -- "provides state" --> Forms
    
    AppContext -- "provides state" --> UI
    
    ProfileContext -- "provides state" --> ProfileComponents
    
    ErpContext -- "provides state" --> ErpComponents
```

Sources: [frontend/src/components/SidePanel/index.jsx](), [frontend/src/components/DeleteModal/index.jsx](), [frontend/src/modules/ProfileModule/components/PasswordModal.jsx](), [frontend/src/modules/ErpPanelModule/DeleteItem.jsx]()

## Detailed Component Structure

### UpdateItem Component

A key component that handles updating ERP entities like Invoices, Quotes, and Payments.

```mermaid
graph TD
    UpdateItem["UpdateItem"]
    PageHeader["PageHeader"]
    Form["Form"]
    Loading["Loading"]
    SaveForm["SaveForm"]
    UpdateForm["UpdateForm (prop)"]
    
    UpdateItem --> PageHeader
    UpdateItem --> Loading
    Loading --> Form
    Form --> UpdateForm
    
    PageHeader --> SaveForm
    
    subgraph "State Management"
        UseSelector["useSelector"]
        UseDispatch["useDispatch"]
        ErpActions["erp.actions"]
    end
    
    UpdateItem -- "uses" --> UseSelector
    UpdateItem -- "uses" --> UseDispatch
    UpdateItem -- "dispatches" --> ErpActions
```

Sources: [frontend/src/modules/ErpPanelModule/UpdateItem.jsx]()

### Payment Recording UI

Specialized UI for recording payments against invoices.

```mermaid
graph TD
    Payment["Payment Component"]
    PageHeader["PageHeader"]
    Descriptions["Descriptions"]
    RecordPayment["RecordPayment"]
    
    Payment --> PageHeader
    Payment --> Row
    Row --> Col1["Col (Client Info)"]
    Row --> Col2["Col (Payment Form)"]
    
    Col1 --> Descriptions
    Col2 --> RecordPayment
```

Sources: [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx]()

## Error Handling UI

The application provides consistent error handling through notifications.

| Error Type | UI Response |
|------------|------------|
| Network Offline | Notification with "No internet connection" message |
| Server Unreachable | Notification with "Problem connecting to server" message |
| JWT Token Expired | Automatic logout and redirect to login page |
| HTTP Error Codes | Notification with error code and message |

Sources: [frontend/src/request/errorHandler.js]()

## Helper Functions for UI Components

Several utility functions support the UI components by formatting data, handling objects, and processing forms.

| Helper Function | Purpose |
|-----------------|---------|
| `valueByString` | Extracts nested property values from objects using dot notation |
| `formatDate` | Formats dates for display |
| `formatDatetime` | Formats date and time for display |
| `moneyFormatter` | Formats currency amounts with proper symbols |
| `toFormData` | Converts form data to FormData for file uploads |

Sources: [frontend/src/utils/helpers.js]()

## Component Relationships in Feature Modules

Different modules reuse the same core components but configure them specifically for their entity types.

```mermaid
graph TD
    subgraph "Entity Modules"
        InvoiceModule["InvoiceModule"]
        QuoteModule["QuoteModule"]
        PaymentModule["PaymentModule"]
    end
    
    subgraph "Core Components"
        ErpPanelModule["ErpPanelModule"]
        ReadItem["ReadItem"]
        UpdateItem["UpdateItem"]
        DeleteItem["DeleteItem"]
    end
    
    InvoiceModule -- "configures" --> ErpPanelModule
    QuoteModule -- "configures" --> ErpPanelModule
    PaymentModule -- "configures" --> ErpPanelModule
    
    ErpPanelModule -- "contains" --> ReadItem
    ErpPanelModule -- "contains" --> UpdateItem
    ErpPanelModule -- "contains" --> DeleteItem
```

Sources: [frontend/src/pages/Invoice/index.jsx](), [frontend/src/pages/Quote/index.jsx](), [frontend/src/modules/ErpPanelModule/ReadItem.jsx](), [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](), [frontend/src/modules/ErpPanelModule/DeleteItem.jsx]()

## Summary

The UI component system in IDURAR ERP/CRM provides a consistent and reusable set of components that work together to create a cohesive user experience. The components are built on top of Ant Design and integrate with Redux for state management and API communication.

The component architecture follows clear patterns for CRUD operations, form handling, and data display, making it easy to extend the application with new features while maintaining consistency across different modules.

For more detailed information about specific component categories, refer to:
- [Form Components](#5.1)
- [DataTable Component](#5.2)
- [ERP Panel Components](#5.3)
- [Profile and Admin Components](#5.4)

---

