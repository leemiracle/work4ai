<!-- source: DeepWiki mcp.deepwiki.com · repo idurar/idurar-erp-crm · page 1 System Overview · fetched 2026-11-17 -->

# System Overview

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
- [image.png](image.png)

</details>



This document provides a high-level overview of the IDURAR ERP/CRM system, its architecture, key components, and their interactions. IDURAR is an open-source Enterprise Resource Planning (ERP) and Customer Relationship Management (CRM) system built on the MERN stack (MongoDB, Express.js, React.js, Node.js) that provides invoice management, payment processing, quotation handling, and customer management capabilities.

For detailed installation instructions, see [Installation Guide](#1.2). For specifics about frontend or backend architecture, see [Frontend Architecture](#2) or [Backend Architecture](#3) respectively.

## Core Technology Stack

IDURAR is built using modern web technologies:

| Layer | Technologies | Purpose |
|-------|--------------|---------|
| Frontend | React.js, Redux, Ant Design | User interface and state management |
| Backend | Node.js, Express.js | API and business logic |
| Database | MongoDB | Data persistence |
| Integration | AWS S3, Resend (email) | External services integration |

Sources: [README.md:15-18](), [frontend/package.json:9-28](), [backend/package.json:16-42]()

## System Architecture

IDURAR follows a client-server architecture with clear separation between frontend and backend components.

**System Architecture Diagram**
```mermaid
graph TD
    subgraph "Client Side"
        Frontend["React Frontend Application"]
        Redux["Redux State Management"]
        AntD["Ant Design UI Framework"]
        i18n["Internationalization System"]
        APIClient["API Client (Axios)"]
    end
    
    subgraph "Server Side"
        Express["Express.js Server"]
        Controllers["Business Logic Controllers"]
        Middleware["Request Processing Middleware"]
        Models["Mongoose Data Models"]
        PDFService["PDF Generation Service"]
    end
    
    subgraph "Data Storage"
        MongoDB["MongoDB Database"]
        S3["AWS S3 File Storage"]
    end
    
    subgraph "External Services"
        EmailService["Email Service (Resend)"]
    end
    
    Frontend --> Redux
    Frontend --> AntD
    Frontend --> i18n
    Redux --> APIClient
    APIClient -- "HTTP/REST API" --> Express
    Express --> Middleware
    Middleware --> Controllers
    Controllers --> Models
    Controllers --> PDFService
    Models --> MongoDB
    Controllers --> S3
    Controllers --> EmailService
```

Sources: [README.md:15-72](), [frontend/src/apps/IdurarOs.jsx:1-73]()

## Main Application Components

The IDURAR system is organized into several key components:

**Component Architecture Diagram**
```mermaid
graph TD
    subgraph "Application Entry"
        main["main.jsx (Entry Point)"]
        RootApp["RootApp.jsx (App Container)"]
        IdurarOs["IdurarOs.jsx (Core Application)"]
    end
    
    subgraph "Authentication and Routing"
        AuthRouter["AuthRouter (Unauthenticated Routes)"]
        AppRouter["AppRouter (Authenticated Routes)"]
        PrivateRoute["PrivateRoute (Auth Guard)"]
        PublicRoute["PublicRoute (Guest Only)"]
    end
    
    subgraph "Core ERP/CRM Modules"
        InvoiceModule["Invoice Management"]
        PaymentModule["Payment Processing"]
        QuoteModule["Quote Management"]
        CustomerModule["Customer Management"]
        DashboardModule["Analytics Dashboard"]
        SettingsModule["System Settings"]
    end
    
    main --> RootApp
    RootApp --> IdurarOs
    IdurarOs --> AuthRouter
    IdurarOs --> AppRouter
    AuthRouter --> PublicRoute
    AppRouter --> PrivateRoute
    PrivateRoute --> "Core ERP/CRM Modules"
```

The application flow starts from the main entry point, which loads the core application component `IdurarOs`. Based on the authentication state, users are directed to either authenticated or public routes.

Sources: [frontend/src/apps/IdurarOs.jsx:1-73]()

## Data Flow

Understanding the data flow through the system is crucial for development and troubleshooting:

**Data Flow Diagram**
```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "React Component"
    participant Store as "Redux Store"
    participant API as "API Client"
    participant Server as "Express Server"
    participant DB as "MongoDB"
    
    User->>UI: User Interaction (e.g., Create Invoice)
    UI->>Store: Dispatch Action
    Store->>API: API Request
    API->>Server: HTTP Request
    Server->>DB: Database Query
    DB->>Server: Query Response
    Server->>API: HTTP Response
    API->>Store: Update State
    Store->>UI: React to State Change
    UI->>User: Show Updated UI
```

This sequence illustrates how data flows through the system when a user interacts with the application, showing the complete request-response cycle.

Sources: [frontend/package.json:9-28](), [backend/package.json:16-42]()

## Key Features

IDURAR provides a comprehensive set of ERP and CRM features:

### Invoice Management
- Create, edit, and delete invoices
- PDF generation and email sending
- Payment tracking and status management

### Payment Management
- Record payments against invoices
- Track payment history
- Generate payment reports

### Quote Management
- Create and send quotes/proposals
- Convert quotes to invoices
- Track quote status and conversions

### Customer Management
- Maintain customer database
- Track customer interactions
- Store customer documents

### Multi-language Support
The system includes internationalization support for over 40 languages, making it usable worldwide.

Sources: [README.md:42-54](), [doc/README.sp.md:39-49](), [doc/README.fr.md:39-51]()

## Installation Requirements

To run IDURAR, you'll need:

- Node.js (20.9.0) and npm (10.2.4)
- MongoDB database
- Git (for cloning the repository)

The installation process involves setting up both the backend and frontend components. For detailed step-by-step instructions, see the [Installation Guide](#1.2).

Sources: [INSTALLATION-INSTRUCTIONS.md:1-132](), [frontend/package.json:4-7](), [backend/package.json:4-7]()

## Authentication System

IDURAR uses JWT (JSON Web Tokens) for authentication and authorization:

**Authentication Flow Diagram**
```mermaid
graph TD
    subgraph "Login Process"
        Login["Login Form"]
        Auth["Auth API"]
        JWT["JWT Generation"]
        Store["Token Storage"]
    end
    
    subgraph "Protected Resources"
        Request["API Request"]
        Middleware["Auth Middleware"]
        Resource["Protected Resource"]
        Denied["Access Denied"]
    end
    
    Login --> Auth
    Auth --> JWT
    JWT --> Store
    
    Request --> Middleware
    Middleware -- "Valid Token" --> Resource
    Middleware -- "Invalid/Missing Token" --> Denied
```

The authentication system manages user sessions and protects resources from unauthorized access.

For more details about the authentication system, see [Authentication System](#3.1).

Sources: [backend/package.json:16-42]()

## Development and Extension

IDURAR is designed to be easily extended and customized:

1. The modular architecture allows for adding new features without modifying existing code
2. The clear separation between frontend and backend components enables independent development
3. The use of standard technologies (React, Express, MongoDB) makes it accessible to many developers

For details on how to extend the system with new features, see [Development Guide](#6).

Sources: [README.md:95-107]()

## Conclusion

IDURAR is a comprehensive open-source ERP/CRM solution that provides essential business management features. Its modern technology stack, modular architecture, and extensive documentation make it suitable for both production use and customization for specific business needs.

For more detailed information about specific aspects of the system, please refer to the linked documentation pages throughout this document.

Sources: [README.md:15-55](), [frontend/package.json:1-46](), [backend/package.json:1-62]()

---

