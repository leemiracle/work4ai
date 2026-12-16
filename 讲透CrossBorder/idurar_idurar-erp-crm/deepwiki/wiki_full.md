# Page: System Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/ErpApp.jsx](frontend/src/apps/ErpApp.jsx)
- [frontend/src/apps/Header/HeaderContainer.jsx](frontend/src/apps/Header/HeaderContainer.jsx)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/apps/Navigation/NavigationContainer.jsx](frontend/src/apps/Navigation/NavigationContainer.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [frontend/src/pages/About.jsx](frontend/src/pages/About.jsx)
- [image.png](image.png)

</details>



This document provides a comprehensive technical overview of the IDURAR ERP/CRM system architecture. It explains the structure and relationships between major system components, how they interact, and the design patterns used throughout the application. This is intended for developers who need to understand the system architecture for development, maintenance, or extension purposes.

For installation instructions, see [Installation Guide](#1.2).

## System Components Overview

IDURAR is an open-source ERP/CRM system built on the MERN stack (MongoDB, Express.js, React.js, Node.js). The system provides functionality for invoice management, payment processing, quote management, customer management, and general business operations.

```mermaid
graph TD
    subgraph "Client Browser"
        Frontend["React Application"]
    end
    
    subgraph "Frontend Architecture"
        ReactApp["React Application"]
        ReduxStore["Redux Store"]
        UI["UI Components"]
        i18n["Internationalization"]
        APIClient["API Client Layer"]
    end
    
    subgraph "Backend Architecture"
        ExpressServer["Express.js Server"]
        Controllers["Controllers"]
        Middleware["Middleware"]
        Models["Mongoose Models"]
        PDFGeneration["PDF Generation"]
    end
    
    subgraph "Database"
        MongoDB[(MongoDB)]
    end
    
    subgraph "External Services"
        EmailService["Email Service"]
        FileStorage["File Storage"]
    end
    
    Frontend --> ReactApp
    ReactApp --> ReduxStore
    ReactApp --> UI
    ReactApp --> i18n
    ReactApp --> APIClient
    APIClient -- "HTTP Requests" --> ExpressServer
    ExpressServer --> Controllers
    ExpressServer --> Middleware
    Controllers --> Models
    Controllers --> PDFGeneration
    Models --> MongoDB
    Controllers --> EmailService
    Controllers --> FileStorage
```

Sources: [README.md:15-16](), [frontend/package.json:9-28](), [backend/package.json:16-42]()

## Technology Stack

### Frontend
- **React.js**: UI library
- **Redux/Toolkit**: State management
- **Ant Design (AntD)**: UI component framework
- **React Router**: Routing system
- **Axios**: HTTP client for API communication
- **Day.js**: Date handling library

### Backend
- **Node.js**: Runtime environment
- **Express.js**: Web application framework
- **MongoDB**: NoSQL database
- **Mongoose**: MongoDB object modeling
- **JWT**: Authentication mechanism
- **html-pdf**: PDF generation for invoices/quotes
- **Bcrypt.js**: Password hashing

Sources: [frontend/package.json:9-28](), [backend/package.json:16-42]()

## Application Architecture

### Frontend Component Hierarchy

The frontend follows a component-based architecture with a clear hierarchy:

```mermaid
graph TD
    IdurarOs["IdurarOs.jsx - Main Application Entry"]
    RootApp["RootApp.jsx"]
    ErpApp["ErpApp.jsx - Authenticated App"]
    AuthRouter["AuthRouter - Authentication Routes"]
    
    IdurarOs --> |"Auth Check"| ErpApp
    IdurarOs --> |"Not Authenticated"| AuthRouter
    
    subgraph "Authenticated Layout"
        ErpLayout["ErpLayout"]
        Header["HeaderContainer"]
        Navigation["NavigationContainer"]
        AppRouter["AppRouter - Protected Routes"]
    end
    
    subgraph "Core Business Modules"
        Dashboard["Dashboard"]
        Invoices["Invoice Management"]
        Quotes["Quote Management"]
        Payments["Payment Management"]
        Customers["Customer Management"]
        Settings["Settings"]
    end
    
    ErpApp --> ErpLayout
    ErpLayout --> Header
    ErpLayout --> Navigation
    ErpLayout --> AppRouter
    
    AppRouter --> Dashboard
    AppRouter --> Invoices
    AppRouter --> Quotes
    AppRouter --> Payments
    AppRouter --> Customers
    AppRouter --> Settings
```

Sources: [frontend/src/apps/IdurarOs.jsx:1-73](), [frontend/src/apps/ErpApp.jsx:1-90](), [frontend/src/apps/Header/HeaderContainer.jsx:1-134](), [frontend/src/apps/Navigation/NavigationContainer.jsx:1-214]()

The application starts with `IdurarOs.jsx` which checks authentication state and renders either the authenticated application (`ErpApp`) or authentication screens through `AuthRouter`. The `ErpApp` component contains the main application layout with header, navigation sidebar, and content area controlled by the routing system.

### Navigation System

The navigation system is implemented in `NavigationContainer.jsx` and uses Ant Design's menu components to provide the main application navigation:

```mermaid
graph LR
    Nav["NavigationContainer"] --> |"Menu Items"| Dashboard["Dashboard"]
    Nav --> |"Menu Items"| Customers["Customers"]
    Nav --> |"Menu Items"| Invoices["Invoices"]
    Nav --> |"Menu Items"| Quotes["Quotes"]
    Nav --> |"Menu Items"| Payments["Payments"]
    Nav --> |"Menu Items"| PaymentModes["Payment Modes"]
    Nav --> |"Menu Items"| Taxes["Taxes"]
    Nav --> |"Menu Items"| Settings["Settings"]
    Nav --> |"Menu Items"| About["About"]
```

Sources: [frontend/src/apps/Navigation/NavigationContainer.jsx:51-98]()

### State Management Architecture

The application uses Redux for centralized state management with a clear pattern:

```mermaid
graph TD
    Components["React Components"] --> |"Dispatch"| Actions["Redux Actions"]
    Actions --> |"API Calls"| ApiClient["API Client"]
    ApiClient --> |"HTTP Requests"| Backend["Backend API"]
    Backend --> |"HTTP Response"| ApiClient
    ApiClient --> |"Update"| Store["Redux Store"]
    Store --> |"State Updates"| Components
```

The Redux store is organized into modules:
- **auth**: Authentication state and user information
- **crud**: Generic CRUD operations for entities
- **settings**: Application configuration
- **app**: UI state and application context

Sources: [frontend/src/apps/IdurarOs.jsx:4-5](), [frontend/src/apps/ErpApp.jsx:3-4]()

## Backend Architecture

### API Structure

The backend follows a structured approach with Express.js routes, controllers, middleware, and models:

```mermaid
graph TD
    ExpressApp["Express App"] --> Middleware["Global Middleware"]
    ExpressApp --> Routes["API Routes"]
    
    Middleware --> BodyParser["Body Parser"]
    Middleware --> CORS["CORS"]
    Middleware --> Authentication["JWT Authentication"]
    Middleware --> ErrorHandler["Error Handler"]
    
    Routes --> AuthRoutes["Auth Routes"]
    Routes --> EntityRoutes["Entity Routes (Invoice, Client, etc.)"]
    Routes --> SettingsRoutes["Settings Routes"]
    
    AuthRoutes --> AuthController["Auth Controller"]
    EntityRoutes --> CrudController["CRUD Controller"]
    SettingsRoutes --> SettingsController["Settings Controller"]
    
    AuthController --> Models["Mongoose Models"]
    CrudController --> Models
    SettingsController --> Models
    
    Models --> MongoDB[(MongoDB)]
```

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js:5-71]()

### Authentication System

The authentication system uses JWT tokens for securing API endpoints:

```mermaid
sequenceDiagram
    participant Client as Client
    participant AuthService as AuthService
    participant Database as Database
    
    Client->>AuthService: Login (email, password)
    AuthService->>Database: Verify Credentials
    Database-->>AuthService: User Data
    AuthService->>AuthService: Generate JWT
    AuthService-->>Client: Return JWT Token
    
    Note over Client,AuthService: Subsequent Requests
    
    Client->>AuthService: API Request with Authorization Header
    AuthService->>AuthService: Validate JWT
    AuthService->>Database: Process Request
    Database-->>AuthService: Return Data
    AuthService-->>Client: Response Data
```

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js:7-59](), [backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js:4-63](), [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js:5-71]()

The authentication flow works as follows:
1. User submits login credentials (email, password)
2. Server validates credentials against stored password hash (bcrypt)
3. On successful validation, server generates JWT token
4. Token is returned to client
5. Client includes token in Authorization header for subsequent requests
6. Server validates token on each protected endpoint
7. User session is tracked in database through `loggedSessions` array

### Database Model Structure

The core data models in the application include:

```mermaid
graph TD
    Admin["Admin - User Accounts"] --> |"has one"| AdminPassword["AdminPassword"]
    Admin --> |"creates"| Invoice["Invoice"]
    Admin --> |"creates"| Quote["Quote"]
    Admin --> |"creates"| Payment["Payment"]
    
    Client["Client - Customers"] --> |"has many"| Invoice
    Client --> |"has many"| Quote
    Client --> |"has many"| Payment
    
    Invoice --> |"has many"| Payment
    Quote --> |"can convert to"| Invoice
    
    PaymentMode["PaymentMode"] --> |"used by"| Payment
    
    Setting["Setting - App Settings"]
```

Each model is implemented as a Mongoose schema with appropriate validation and relationships.

## Core Business Modules

The application is organized around several core business modules:

```mermaid
graph TD
    Dashboard["Dashboard - Overview"]
    Customers["Customer Management"]
    Invoices["Invoice Management"]
    Quotes["Quote Management"]
    Payments["Payment Management"]
    Settings["Settings"]
    
    Dashboard --> |"summarizes"| Invoices
    Dashboard --> |"summarizes"| Payments
    Dashboard --> |"summarizes"| Quotes
    
    Invoices --> |"references"| Customers
    Quotes --> |"references"| Customers
    Payments --> |"references"| Invoices
    
    Invoices --> |"generates"| InvoicePDF["PDF Generation"]
    Quotes --> |"generates"| QuotePDF["PDF Generation"]
```

Sources: [frontend/src/apps/Navigation/NavigationContainer.jsx:51-98]()

Each module typically follows a CRUD pattern with:
- List view with filtering and pagination
- Create form for new records
- Edit form for existing records
- Detail view with actions
- PDF generation (for invoices and quotes)

## Frontend-Backend Communication

The frontend communicates with the backend through RESTful API calls:

```mermaid
graph LR
    Components["React Components"] --> Actions["Redux Actions"]
    Actions --> ApiClient["API Client"]
    ApiClient --> Axios["Axios HTTP Client"]
    Axios --> |"HTTP Requests"| ExpressApi["Express.js API"]
    ExpressApi --> |"HTTP Responses"| Axios
    Axios --> ApiClient
    ApiClient --> Actions
    Actions --> Store["Redux Store"]
    Store --> Components
```

The typical data flow is:
1. User interacts with a React component
2. Component dispatches a Redux action
3. Action creator makes API call using Axios
4. Express.js API processes the request
5. Response is returned to the action creator
6. Action creator dispatches success/failure action
7. Redux store is updated
8. Components re-render with new data

## Internationalization System

IDURAR includes a robust internationalization system supporting over 40 languages:

```mermaid
graph TD
    App["Application"] --> Localization["Localization Provider"]
    Localization --> LanguageFiles["Language Files"]
    App --> useLanguage["useLanguage Hook"]
    useLanguage --> Localization
    Components["UI Components"] --> useLanguage
```

Sources: [frontend/src/apps/Header/HeaderContainer.jsx:13-21](), [frontend/src/apps/Navigation/NavigationContainer.jsx:7-11]()

The internationalization system uses:
- Language files with translations
- A localization provider that manages the current language
- A custom hook (`useLanguage`) that components use to access translations

## Responsive Design

The application uses responsive design to adapt to different screen sizes:

```mermaid
graph TD
    useResponsive["useResponsive Hook"]
    ErpApp["ErpApp.jsx"]
    Navigation["NavigationContainer.jsx"]
    
    useResponsive --> |"Provides Screen Size"| ErpApp
    useResponsive --> |"Provides Screen Size"| Navigation
    
    ErpApp --> |"Mobile Layout"| MobileView["Mobile Layout"]
    ErpApp --> |"Desktop Layout"| DesktopView["Desktop Layout"]
    
    Navigation --> |"Mobile"| MobileSidebar["Drawer Menu"]
    Navigation --> |"Desktop"| DesktopSidebar["Persistent Sidebar"]
```

Sources: [frontend/src/apps/ErpApp.jsx:32-86](), [frontend/src/apps/Navigation/NavigationContainer.jsx:34-36]()

The responsive behavior is implemented through:
- A custom hook (`useResponsive`) that detects device type
- Conditional rendering based on device type
- Different layouts for mobile and desktop
- Ant Design's responsive grid system

## Deployment Architecture

The application can be deployed in different environments:

```mermaid
graph TD
    Source["Source Code"] --> Development["Development Environment"]
    Source --> Production["Production Environment"]
    
    Development --> FrontendDevServer["Frontend Dev Server (Vite)"]
    Development --> BackendDevServer["Backend Dev Server (Nodemon)"]
    Development --> LocalDatabase["Local MongoDB"]
    
    Production --> BuildProcess["Build Process"]
    BuildProcess --> FrontendBuild["Frontend Build (Static Files)"]
    BuildProcess --> BackendBuild["Backend Build"]
    
    FrontendBuild --> WebServer["Web Server (Nginx, etc.)"]
    BackendBuild --> AppServer["Application Server (Node.js)"]
    AppServer --> CloudDatabase["Cloud MongoDB"]
    
    WebServer --> |"Serves"| Browser["Client Browser"]
    Browser --> |"API Requests"| AppServer
```

Sources: [INSTALLATION-INSTRUCTIONS.md:1-132](), [frontend/package.json:30-36](), [backend/package.json:8-15]()

## Conclusion

The IDURAR ERP/CRM system is built on modern web technologies with a clear separation of concerns between frontend and backend. The modular architecture makes it extensible and maintainable, while the use of industry-standard patterns ensures reliability and scalability. 

The system is designed to be customizable for different business needs and can be deployed in various environments from local development to cloud hosting.

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/.env](backend/.env)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [backend/src/public/uploads/setting/company-logo.png](backend/src/public/uploads/setting/company-logo.png)
- [backend/src/utils/currency.js](backend/src/utils/currency.js)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/.env](frontend/.env)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [frontend/temp.env](frontend/temp.env)
- [image.png](image.png)

</details>



This document provides step-by-step instructions for installing and configuring the IDURAR ERP/CRM system for both development and production environments. The guide covers prerequisites, system architecture, environment setup, and common troubleshooting steps. For information about deploying the application to production environments, see [Deployment](#6.3).

## System Requirements

Before installing IDURAR ERP/CRM, ensure your system meets the following requirements:

| Component | Version |
|-----------|---------|
| Node.js   | 20.9.0  |
| npm       | 10.2.4  |
| MongoDB   | 4.0+    |
| Git       | Any recent version |

Sources: [frontend/package.json:4-7](), [backend/package.json:4-7]()

## System Architecture Overview

```mermaid
flowchart TD
    subgraph "Client Browser"
        Frontend["Frontend Application (React.js)"]
    end
    
    subgraph "Server Environment"
        Backend["Backend Application (Express.js)"]
        MongoDB[(MongoDB Database)]
        FileStorage["File Storage"]
    end
    
    Frontend -->|"HTTP/API Requests"| Backend
    Backend -->|"CRUD Operations"| MongoDB
    Backend -->|"File Operations"| FileStorage
```

The IDURAR system consists of two main components:

1. **Frontend**: A React.js application built with Ant Design and Redux
2. **Backend**: An Express.js application with MongoDB database

Sources: [README.md:15-16](), [frontend/package.json:9-29](), [backend/package.json:8-43]()

## Development Environment Setup

### 1. Clone the Repository

```bash
git clone https://github.com/idurar/idurar-erp-crm.git
cd idurar-erp-crm
```

Sources: [README.md:77-78](), [INSTALLATION-INSTRUCTIONS.md:5-11]()

### 2. MongoDB Setup

```mermaid
flowchart LR
    A["Create MongoDB Account"] --> B["Create Database Cluster"]
    B --> C["Whitelist IP Address"]
    C --> D["Get MongoDB URI"]
    D --> E["Update .env File"]
```

1. Create a MongoDB account by signing up at [MongoDB's website](https://www.mongodb.com/)
2. Create a new database cluster by following MongoDB's documentation
3. Add your current IP address to the MongoDB database's IP whitelist to allow connections
4. Note down the "Connect to your application URI" for the database (replace `<password>` with your actual password)

Sources: [INSTALLATION-INSTRUCTIONS.md:13-18]()

### 3. Environment Configuration

#### Backend Configuration

1. Create or edit the `.env` file in the `/backend` directory:

```bash
DATABASE="your-mongodb-uri"
JWT_SECRET="your_private_jwt_secret_key"
NODE_ENV="development"
OPENSSL_CONF='/dev/null'
PUBLIC_SERVER_FILE="http://localhost:8888/"
# Optional for additional features:
# RESEND_API="your_resend_api_key"
# OPENAI_API_KEY="your_openai_api_key"
```

Replace "your-mongodb-uri" with the actual URI of your MongoDB database.

Sources: [backend/.env:1-8](), [INSTALLATION-INSTRUCTIONS.md:21-34]()

#### Frontend Configuration

1. Edit the `.env` file in the `/frontend` directory:

```bash
VITE_FILE_BASE_URL='http://localhost:8888/'
VITE_BACKEND_SERVER="http://localhost:8888/"
PROD=false
```

If you're running the backend on a different port or host, update the `VITE_BACKEND_SERVER` accordingly.

Sources: [frontend/.env:1-5](), [frontend/temp.env:1-2]()

### 4. Backend Setup

```mermaid
flowchart TB
    A["Install Dependencies"] --> B["Run Setup Script"]
    B --> C["Run Backend Server"]
    
    subgraph "Setup Process"
        B --> D["Database Initialization"]
        D --> E["Admin Account Creation"]
        E --> F["Initial Configuration"]
    end
```

1. Navigate to the backend directory:

```bash
cd backend
```

2. Install backend dependencies:

```bash
npm install
```

3. Run the setup script to initialize the database and create necessary configurations:

```bash
npm run setup
```

4. Start the backend development server:

```bash
npm run dev
```

The backend server will start and listen on the configured port (typically 8888).

Sources: [INSTALLATION-INSTRUCTIONS.md:37-69](), [backend/package.json:8-14]()

### 5. Frontend Setup

1. Open a new terminal window and navigate to the frontend directory:

```bash
cd frontend
```

2. Install frontend dependencies:

```bash
npm install
```

3. Start the frontend development server:

```bash
npm run dev
```

The frontend server will start and you'll be able to access the application at `http://localhost:3000` in your web browser.

Sources: [INSTALLATION-INSTRUCTIONS.md:71-91](), [frontend/package.json:30-36]()

## OpenSSL Error Troubleshooting

If you encounter an OpenSSL error while running the frontend server, this is likely caused by Node.js v17+ compatibility issues with OpenSSL. Try one of these solutions:

1. Upgrade to Node.js v20 (recommended approach based on package.json requirements)

2. Enable legacy OpenSSL provider:

For Unix-like systems (Linux, macOS, Git bash):
```bash
export NODE_OPTIONS=--openssl-legacy-provider
```

For Windows command prompt:
```bash
set NODE_OPTIONS=--openssl-legacy-provider
```

For PowerShell:
```bash
$env:NODE_OPTIONS = "--openssl-legacy-provider"
```

Then run the frontend server again:
```bash
npm run dev
```

Sources: [INSTALLATION-INSTRUCTIONS.md:93-130]()

## Docker Compose Setup (Alternative)

IDURAR can also be set up using Docker Compose for local development:

1. Configure any additional environment variables in the `docker-compose.yml` file
2. Run the following command to build and start the containers:

```bash
docker-compose up -d
```

This will build the images and start containers for the frontend, backend, and MongoDB.

**Note**: This Docker Compose configuration is intended for local development only.

Sources: [doc/README.sp.md:111-127](), [doc/README.fr.md:110-127]()

## Post-Installation

After completing the installation, you can access:

1. Frontend application: `http://localhost:3000`
2. Backend API: `http://localhost:8888`

Default login credentials may be provided in the demo version:
- Username: admin@demo.com
- Password: admin123

Sources: [doc/README.fr.md:22-26](), [doc/README.sp.md:22-26]()

## System Components Structure

```mermaid
flowchart TD
    subgraph "Frontend Structure"
        FE["Frontend (React.js)"]
        FE --> Components["UI Components"]
        FE --> Redux["Redux State Management"]
        FE --> Routes["Routes"]
        FE --> Services["API Services"]
        
        Components --> AntD["Ant Design Components"]
        Components --> Custom["Custom Components"]
        
        Redux --> Store["Store"]
        Redux --> Actions["Actions"]
        Redux --> Reducers["Reducers"]
        
        Routes --> PublicRoutes["Public Routes"]
        Routes --> PrivateRoutes["Private Routes"]
    end
    
    subgraph "Backend Structure"
        BE["Backend (Express.js)"]
        BE --> Controllers["Controllers"]
        BE --> Models["Mongoose Models"]
        BE --> Routes["API Routes"]
        BE --> Middleware["Middleware"]
        BE --> Utils["Utilities"]
        
        Controllers --> InvoiceController["Invoice Controller"]
        Controllers --> QuoteController["Quote Controller"]
        Controllers --> PaymentController["Payment Controller"]
        Controllers --> CustomerController["Customer Controller"]
        
        Models --> InvoiceModel["Invoice Model"]
        Models --> QuoteModel["Quote Model"]
        Models --> PaymentModel["Payment Model"]
        Models --> CustomerModel["Customer Model"]
    end
    
    FE -->|"API Calls"| BE
```

This diagram illustrates the main components of both the frontend and backend parts of the IDURAR ERP/CRM system, showing their structural relationships.

Sources: [frontend/src/apps/IdurarOs.jsx:1-73](), [frontend/package.json:9-29](), [backend/package.json:16-42]()

## Environment Variables Reference

### Backend Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| DATABASE | MongoDB connection URI | mongodb://localhost:27017 |
| JWT_SECRET | Secret key for JWT tokens | your_private_jwt_secret_key |
| NODE_ENV | Environment (development/production) | development |
| OPENSSL_CONF | OpenSSL configuration path | /dev/null |
| PUBLIC_SERVER_FILE | Public server file URL | http://localhost:8888/ |
| RESEND_API | Resend API key (optional) | your_resend_api_key |
| OPENAI_API_KEY | OpenAI API key (optional) | your_openai_api_key |

### Frontend Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| VITE_FILE_BASE_URL | URL for file resources | http://localhost:8888/ |
| VITE_BACKEND_SERVER | Backend server URL | http://localhost:8888/ |
| PROD | Production mode flag | false |

Sources: [backend/.env:1-8](), [frontend/.env:1-5]()

## Currency Support

IDURAR includes support for multiple currencies in its financial modules. The system supports a wide range of currencies, including USD, EUR, GBP, CAD, AUD, and many others. You can configure the default currency in the application settings after installation.

Sources: [backend/src/utils/currency.js:1-126]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| MongoDB connection errors | Verify your MongoDB URI and ensure IP whitelist includes your current IP |
| OpenSSL errors | Follow the OpenSSL troubleshooting steps provided above |
| Port conflicts | Change the port in the respective configuration files if default ports are in use |
| Node.js version mismatch | Install Node.js v20.9.0 as specified in the package.json files |
| Missing environment variables | Check that all required environment variables are correctly set in .env files |

If you continue experiencing issues after trying these solutions, check the project's GitHub issues page or consider contributing by reporting the issue following the guidelines in the CONTRIBUTING.md file.

Sources: [INSTALLATION-INSTRUCTIONS.md:93-131](), [frontend/package.json:4-7](), [backend/package.json:4-7]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/index.html](frontend/index.html)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/ErpApp.jsx](frontend/src/apps/ErpApp.jsx)
- [frontend/src/apps/Header/HeaderContainer.jsx](frontend/src/apps/Header/HeaderContainer.jsx)
- [frontend/src/apps/Header/UpgradeButton.jsx](frontend/src/apps/Header/UpgradeButton.jsx)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/apps/Navigation/NavigationContainer.jsx](frontend/src/apps/Navigation/NavigationContainer.jsx)
- [frontend/src/components/PageLoader/index.jsx](frontend/src/components/PageLoader/index.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/forms/ForgetPasswordForm.jsx](frontend/src/forms/ForgetPasswordForm.jsx)
- [frontend/src/forms/LoginForm.jsx](frontend/src/forms/LoginForm.jsx)
- [frontend/src/forms/RegisterForm.jsx](frontend/src/forms/RegisterForm.jsx)
- [frontend/src/layout/AuthLayout/index.jsx](frontend/src/layout/AuthLayout/index.jsx)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [frontend/src/modules/AuthModule/SideContent.jsx](frontend/src/modules/AuthModule/SideContent.jsx)
- [frontend/src/modules/AuthModule/index.jsx](frontend/src/modules/AuthModule/index.jsx)
- [frontend/src/pages/About.jsx](frontend/src/pages/About.jsx)
- [frontend/src/style/partials/auth.css](frontend/src/style/partials/auth.css)
- [frontend/src/style/partials/customAntd.css](frontend/src/style/partials/customAntd.css)
- [frontend/src/style/partials/navigation.css](frontend/src/style/partials/navigation.css)
- [image.png](image.png)

</details>



This page documents the frontend architecture of the IDURAR ERP/CRM system. It covers the structure, organization, key components, and design patterns used in the frontend codebase. For information about the backend architecture, see [Backend Architecture](#3).

## Overview

The IDURAR frontend is built as a single-page application (SPA) using React.js with a component-based architecture. It leverages Redux for state management, React Router for navigation, Ant Design for UI components, and supports internationalization through a custom implementation.

### Technology Stack

| Technology | Purpose |
|------------|---------|
| React.js | UI library for building component-based interfaces |
| Redux/Redux Toolkit | State management |
| React Router | Navigation and routing |
| Ant Design | UI component library |
| Vite | Build tool and development server |
| Axios | HTTP client for API communication |

Sources: [frontend/package.json:9-28](), [frontend/index.html:12-16]()

## Application Structure

### Entry Points and Root Components

The application entry begins with `main.jsx`, which renders the root `IdurarOs` component. This component serves as the application's foundation, determining whether to render the authenticated application (`ErpApp`) or authentication routes (`AuthRouter`).

```mermaid
flowchart TD
    subgraph "Entry Flow"
        main["main.jsx"]
        IdurarOs["IdurarOs.jsx"]
        ErpApp["ErpApp.jsx"]
        AuthRouter["AuthRouter.jsx"]
        
        main --> IdurarOs
        IdurarOs -- "isLoggedIn" --> ErpApp
        IdurarOs -- "!isLoggedIn" --> AuthRouter
    end
    
    subgraph "Auth Pages"
        Login["Login Page"]
        Register["Register Page"]
        ForgetPassword["ForgetPassword Page"]
        ResetPassword["ResetPassword Page"]
        
        AuthRouter --> Login
        AuthRouter --> Register
        AuthRouter --> ForgetPassword
        AuthRouter --> ResetPassword
    end
    
    subgraph "Main Application"
        AppRouter["AppRouter.jsx"]
        Dashboard["Dashboard"]
        Invoice["Invoice"]
        Payment["Payment"]
        Customer["Customer"]
        Settings["Settings"]
        
        ErpApp --> AppRouter
        AppRouter --> Dashboard
        AppRouter --> Invoice
        AppRouter --> Payment
        AppRouter --> Customer
        AppRouter --> Settings
    end
```

Sources: [frontend/src/apps/IdurarOs.jsx:23-73](), [frontend/src/apps/ErpApp.jsx:25-90](), [frontend/index.html:15-16]()

### Main Layout Structure

The authenticated application uses a layout with three main sections:

1. **Navigation sidebar** - Contains the application menu
2. **Header** - Contains user profile information and actions
3. **Content area** - Renders the current route from `AppRouter`

```mermaid
flowchart TD
    subgraph "Layout Structure"
        ErpLayout["ErpApp Layout"]
        Navigation["Navigation Component"]
        Header["HeaderContent Component"]
        Content["Content Area"]
        AppRouter["AppRouter Component"]
        
        ErpLayout --> Navigation
        ErpLayout --> Header
        ErpLayout --> Content
        Content --> AppRouter
    end
    
    subgraph "Navigation"
        NavMenu["Navigation Menu"]
        NavItem1["Dashboard Item"]
        NavItem2["Invoice Item"]
        NavItem3["Payment Item"]
        NavItem4["Customer Item"]
        NavItem5["Settings Item"]
        
        NavMenu --> NavItem1
        NavMenu --> NavItem2
        NavMenu --> NavItem3
        NavMenu --> NavItem4
        NavMenu --> NavItem5
    end
    
    subgraph "Header"
        ProfileDropdown["Profile Dropdown"]
        UpgradeButton["Upgrade Button"]
        
        Header --> ProfileDropdown
        Header --> UpgradeButton
    end
```

Sources: [frontend/src/apps/ErpApp.jsx:52-89](), [frontend/src/apps/Navigation/NavigationContainer.jsx:31-213](), [frontend/src/apps/Header/HeaderContainer.jsx:17-129]()

## Component Organization

The frontend codebase organizes components into several directories based on their purpose and scope:

```mermaid
graph TD
    subgraph "Frontend Directory Structure"
        apps["apps/"]
        modules["modules/"]
        components["components/"]
        forms["forms/"]
        router["router/"]
        redux["redux/"]
        locale["locale/"]
        style["style/"]
    end
    
    apps --> |"Root components"| RootComponents["IdurarOs.jsx\nErpApp.jsx"]
    apps --> |"Layout components"| LayoutComponents["Navigation/\nHeader/"]
    
    modules --> |"Feature modules"| FeatureModules["AuthModule/\nOther modules"]
    
    components --> |"Reusable components"| ReusableComponents["PageLoader/\nOther components"]
    
    forms --> |"Form components"| FormComponents["LoginForm.jsx\nRegisterForm.jsx\nForgetPasswordForm.jsx"]
    
    router --> |"Routing components"| RoutingComponents["AppRouter.jsx\nAuthRouter.jsx"]
    
    redux --> |"State management"| StateManagement["auth/\nsettings/\nOther slices"]
    
    locale --> |"Internationalization"| I18n["useLanguage.jsx\nLocalization.jsx"]
    
    style --> |"Styling"| Styling["partials/\nimages/"]
```

Sources: [frontend/src/apps/IdurarOs.jsx:1-73](), [frontend/src/apps/ErpApp.jsx:1-90](), [frontend/src/modules/AuthModule/index.jsx:1-46](), [frontend/src/components/PageLoader/index.jsx:1-14](), [frontend/src/forms/LoginForm.jsx:1-56](), [frontend/src/forms/RegisterForm.jsx:1-112]()

## Authentication System

The authentication system handles user login, registration, password recovery, and session management. It uses the following components:

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant AuthPage as "Auth Page"
    participant AuthForm as "Auth Form"
    participant Redux as "Redux Store"
    participant API as "Backend API"

    User->>AuthPage: Access login/register page
    AuthPage->>AuthForm: Render form
    User->>AuthForm: Fill credentials
    AuthForm->>Redux: Dispatch auth action
    Redux->>API: Send auth request
    API->>Redux: Return JWT token
    Redux->>Redux: Store auth state
    Redux->>User: Redirect to main app
```

### Authentication Components

The authentication system uses a modular approach with components for different authentication actions:

- `AuthModule` - Base component for all auth pages
- `LoginForm` - Form for user login
- `RegisterForm` - Form for user registration
- `ForgetPasswordForm` - Form for password recovery
- `AuthLayout` - Layout for auth pages with side content

Sources: [frontend/src/modules/AuthModule/index.jsx:1-46](), [frontend/src/forms/LoginForm.jsx:1-56](), [frontend/src/forms/RegisterForm.jsx:1-112](), [frontend/src/forms/ForgetPasswordForm.jsx:1-30](), [frontend/src/layout/AuthLayout/index.jsx:1-34]()

## State Management

The application uses Redux for state management, with Redux Toolkit to simplify store configuration and state updates.

### Redux Store Structure

```mermaid
flowchart TD
    subgraph "Redux Store"
        AuthState["Auth State"]
        SettingsState["Settings State"]
        CRUDState["CRUD State"]
        AppState["App State"]
    end
    
    subgraph "Actions"
        AuthActions["Auth Actions"]
        SettingsActions["Settings Actions"]
        CRUDActions["CRUD Actions"]
        AppActions["App Actions"]
    end
    
    subgraph "Selectors"
        AuthSelectors["Auth Selectors"]
        SettingsSelectors["Settings Selectors"]
        CRUDSelectors["CRUD Selectors"]
        AppSelectors["App Selectors"]
    end
    
    subgraph "Components"
        AuthComponents["Auth Components"]
        SettingsComponents["Settings Components"]
        CRUDComponents["CRUD Components"]
        AppComponents["App Components"]
    end
    
    AuthActions --> AuthState
    SettingsActions --> SettingsState
    CRUDActions --> CRUDState
    AppActions --> AppState
    
    AuthState --> AuthSelectors
    SettingsState --> SettingsSelectors
    CRUDState --> CRUDSelectors
    AppState --> AppSelectors
    
    AuthSelectors --> AuthComponents
    SettingsSelectors --> SettingsComponents
    CRUDSelectors --> CRUDComponents
    AppSelectors --> AppComponents
    
    AuthComponents --> AuthActions
    SettingsComponents --> SettingsActions
    CRUDComponents --> CRUDActions
    AppComponents --> AppActions
```

Key state slices include:

1. **Auth State** - Manages authentication status, user information, and permissions
2. **Settings State** - Manages application settings and preferences
3. **CRUD State** - Manages data for CRUD operations (create, read, update, delete)
4. **App State** - Manages general application state like navigation state

Sources: [frontend/src/apps/IdurarOs.jsx:4-4](), [frontend/src/apps/ErpApp.jsx:3-17](), [frontend/src/apps/Header/HeaderContainer.jsx:1-9]()

## Routing System

The application uses React Router for navigation, with separate routers for authenticated and non-authenticated routes.

### Routing Structure

```mermaid
flowchart TD
    subgraph "Routing System"
        AppRouter["AppRouter.jsx"]
        AuthRouter["AuthRouter.jsx"]
        PrivateRoute["PrivateRoute Component"]
        PublicRoute["PublicRoute Component"]
    end
    
    subgraph "Auth Routes"
        Login["Login Route"]
        Register["Register Route"]
        ForgetPassword["ForgetPassword Route"]
        ResetPassword["ResetPassword Route"]
    end
    
    subgraph "Main Routes"
        Dashboard["Dashboard Route"]
        Invoice["Invoice Routes"]
        Payment["Payment Routes"]
        Customer["Customer Routes"]
        Settings["Settings Routes"]
    end
    
    AuthRouter --> PublicRoute
    PublicRoute --> Login
    PublicRoute --> Register
    PublicRoute --> ForgetPassword
    PublicRoute --> ResetPassword
    
    AppRouter --> PrivateRoute
    PrivateRoute --> Dashboard
    PrivateRoute --> Invoice
    PrivateRoute --> Payment
    PrivateRoute --> Customer
    PrivateRoute --> Settings
```

The routing system ensures that:
- Authenticated users can only access protected routes
- Non-authenticated users are redirected to login
- Authenticated users attempting to access auth pages are redirected to the main application

Sources: [frontend/src/apps/IdurarOs.jsx:8-8](), [frontend/src/apps/ErpApp.jsx:19-19]()

## Internationalization (i18n)

The application supports multiple languages through a custom internationalization implementation:

### i18n System Components

1. **Localization** - Wrapper component that provides language context
2. **useLanguage** - Hook for accessing translations
3. **Translation files** - JSON files containing translations for each supported language

```mermaid
flowchart TD
    subgraph "Internationalization System"
        Localization["Localization Component"]
        useLanguage["useLanguage Hook"]
        TranslationFiles["Translation Files"]
    end
    
    subgraph "Application Components"
        Components["React Components"]
    end
    
    TranslationFiles --> Localization
    Localization --> useLanguage
    useLanguage --> Components
    
    subgraph "Languages"
        EN["English"]
        FR["French"]
        ES["Spanish"]
        DE["German"]
        OtherLangs["Other Languages..."]
    end
    
    Localization --> EN
    Localization --> FR
    Localization --> ES
    Localization --> DE
    Localization --> OtherLangs
```

The internationalization system is used throughout the application, with most user-facing text being run through the `translate` function from the `useLanguage` hook.

Sources: [frontend/src/apps/IdurarOs.jsx:8-8](), [frontend/src/apps/Header/HeaderContainer.jsx:13-13](), [frontend/src/apps/Header/UpgradeButton.jsx:7-10](), [frontend/src/apps/Navigation/NavigationContainer.jsx:7-7](), [frontend/src/forms/LoginForm.jsx:5-5]()

## UI Framework and Styling

### Ant Design Integration

The application uses Ant Design (AntD) as its primary UI component library. Key components include:

- **Layout components**: `Layout`, `Content`, `Sider`, `Header`
- **Navigation components**: `Menu`, `Dropdown`
- **Form components**: `Form`, `Input`, `Button`
- **Data display components**: `Table`, `List`

### Custom Styling

In addition to Ant Design styles, the application includes custom CSS files:

- **Global styles**: Basic styling for the entire application
- **Component-specific styles**: Styling for specific components like Navigation, Header
- **Layout styles**: Styling for layout components
- **Auth styles**: Styling for authentication pages

```mermaid
flowchart TD
    subgraph "Styling System"
        AntDesign["Ant Design"]
        CustomCSS["Custom CSS"]
    end
    
    subgraph "Custom CSS Files"
        GlobalCSS["Global CSS"]
        NavigationCSS["Navigation CSS"]
        AuthCSS["Auth CSS"]
        CustomAntD["Customized AntD"]
    end
    
    subgraph "Components"
        UIComponents["UI Components"]
    end
    
    AntDesign --> UIComponents
    CustomCSS --> UIComponents
    
    CustomCSS --> GlobalCSS
    CustomCSS --> NavigationCSS
    CustomCSS --> AuthCSS
    CustomCSS --> CustomAntD
```

Sources: [frontend/src/style/partials/customAntd.css:1-93](), [frontend/src/style/partials/navigation.css:1-65](), [frontend/src/style/partials/auth.css:1-41]()

## API Communication

The frontend communicates with the backend API through a centralized request handler. The communication follows this pattern:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Action as "Redux Action"
    participant APIClient as "API Client"
    participant Backend as "Backend API"
    
    Component->>Action: Dispatch action
    Action->>APIClient: Make API request
    APIClient->>Backend: HTTP request
    Backend->>APIClient: HTTP response
    APIClient->>Action: Process response
    Action->>Component: Update state
```

### Authentication and API Security

API requests include authentication information through:

1. **JWT Token**: Included in the Authorization header for authenticated requests
2. **Error Handling**: Centralized error handling for API responses, including authentication errors
3. **Session Management**: Automatic logout on authentication failure

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js:1-71](), [backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js:1-36]()

## Responsive Design

The application is designed to work on both desktop and mobile devices:

```mermaid
flowchart TD
    subgraph "Responsive Design"
        Responsive["useResponsive Hook"]
        LayoutSwitch["Layout Switching"]
        SidebarCollapse["Sidebar Collapsing"]
        MobileMenu["Mobile Menu"]
    end
    
    Responsive --> LayoutSwitch
    Responsive --> SidebarCollapse
    Responsive --> MobileMenu
    
    subgraph "Device Types"
        Desktop["Desktop Layout"]
        Tablet["Tablet Layout"]
        Mobile["Mobile Layout"]
    end
    
    LayoutSwitch --> Desktop
    LayoutSwitch --> Mobile
    
    SidebarCollapse --> Desktop
    SidebarCollapse --> Tablet
    
    MobileMenu --> Mobile
```

The responsive design features include:

1. **Adaptive Layout**: Different layouts for desktop and mobile devices
2. **Collapsible Sidebar**: Navigation can be collapsed on smaller screens
3. **Mobile Navigation**: Drawer-based navigation for mobile devices

Sources: [frontend/src/apps/Navigation/NavigationContainer.jsx:33-36](), [frontend/src/apps/ErpApp.jsx:32-32](), [frontend/src/apps/ErpApp.jsx:56-86]()

## Performance Considerations

The application implements several performance optimizations:

1. **Lazy Loading**: Core components are lazy-loaded to reduce initial bundle size
2. **Code Splitting**: Application is split into smaller chunks that load as needed
3. **Suspense**: React Suspense is used for loading states during code splitting

```mermaid
flowchart TD
    subgraph "Performance Optimizations"
        LazyLoading["Lazy Loading"]
        CodeSplitting["Code Splitting"]
        Suspense["React Suspense"]
        Memoization["Component Memoization"]
    end
    
    subgraph "Loading States"
        PageLoader["PageLoader Component"]
    end
    
    LazyLoading --> CodeSplitting
    CodeSplitting --> Suspense
    Suspense --> PageLoader
```

Sources: [frontend/src/apps/IdurarOs.jsx:1-1](), [frontend/src/apps/IdurarOs.jsx:11-16](), [frontend/src/components/PageLoader/index.jsx:1-14]()

## Conclusion

The frontend architecture of the IDURAR ERP/CRM system follows modern React development practices with a component-based structure, centralized state management, and modular organization. The use of Ant Design provides a consistent UI experience, while the custom routing and authentication systems ensure secure access to application features.

The architecture is designed to be maintainable, scalable, and performant, with clear separation of concerns between different parts of the application.

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/src/controllers/appControllers/invoiceController/create.js](backend/src/controllers/appControllers/invoiceController/create.js)
- [backend/src/controllers/appControllers/paymentController/create.js](backend/src/controllers/appControllers/paymentController/create.js)
- [backend/src/controllers/appControllers/quoteController/create.js](backend/src/controllers/appControllers/quoteController/create.js)
- [frontend/src/RootApp.jsx](frontend/src/RootApp.jsx)
- [frontend/src/locale/antdLocale.js](frontend/src/locale/antdLocale.js)
- [frontend/src/locale/coreTranslation.js](frontend/src/locale/coreTranslation.js)
- [frontend/src/locale/translation/en_us.js](frontend/src/locale/translation/en_us.js)
- [frontend/src/locale/translation/otherTranslation.js](frontend/src/locale/translation/otherTranslation.js)
- [frontend/src/locale/translation/translation.js](frontend/src/locale/translation/translation.js)
- [frontend/src/main.jsx](frontend/src/main.jsx)
- [frontend/src/pages/Payment/index.jsx](frontend/src/pages/Payment/index.jsx)

</details>



## Purpose and Scope

This document describes the internationalization (i18n) system of the IDURAR ERP/CRM application. It covers the translation architecture, how language files are structured, and how components access translations. For information about UI components that use this system, see [UI Components](#5).

## Overview

The IDURAR ERP/CRM application implements a straightforward internationalization system that enables content display in multiple languages. The system consists of translation files, a language hook for React components, and integration with Ant Design's localization system.

Sources: [frontend/src/locale/antdLocale.js](), [frontend/src/locale/translation/translation.js](), [frontend/src/locale/translation/en_us.js](), [frontend/src/locale/coreTranslation.js]()

## System Architecture

### Internationalization Architecture Diagram

```mermaid
graph TD
    subgraph "I18n Core System"
        coreTranslation["coreTranslation.js\n(Available Languages)"]
        translation["translation.js\n(Language Registry)"]
        useLanguage["useLanguage Hook\n(Translation Consumer)"]
        antdLocale["antdLocale.js\n(Ant Design Localization)"]
    end
    
    subgraph "Translation Files"
        en_us["en_us.js\n(English Translations)"]
        otherLang["otherTranslation.js\n(Extension Point)"]
    end
    
    subgraph "Usage in Components"
        Components["React Components"]
        AntdComponents["Ant Design Components"]
    end
    
    coreTranslation --> translation
    en_us --> translation
    otherLang --> translation
    
    translation --> useLanguage
    antdLocale --> useLanguage
    
    useLanguage --> Components
    useLanguage --> AntdComponents
```

Sources: [frontend/src/locale/antdLocale.js](), [frontend/src/locale/translation/translation.js](), [frontend/src/locale/coreTranslation.js](), [frontend/src/locale/translation/otherTranslation.js]()

## Key Components

### Translation Registry

The translation system is built around several key files:

1. **Core Translation List** (`coreTranslation.js`): A list of supported languages in the application.
   ```javascript
   const coreTranslation = ['en_us'];
   ```

2. **Translation Registry** (`translation.js`): Imports all language files and exports them as a single object.
   ```javascript
   import en_us from './en_us';
   
   const languages = {
     en_us,
   };
   ```

3. **Ant Design Localization** (`antdLocale.js`): Provides locale information for Ant Design components.
   ```javascript
   import en_US from 'antd/es/locale/en_US';
   
   const antdLocale = {
     en_us: en_US,
   };
   ```

Sources: [frontend/src/locale/coreTranslation.js](), [frontend/src/locale/translation/translation.js](), [frontend/src/locale/antdLocale.js]()

### Translation Files Structure

```mermaid
graph TD
    subgraph "Translation Directory Structure"
        locale["locale/"]
        translation["locale/translation/"]
        coreTranslation["coreTranslation.js"]
        antdLocale["antdLocale.js"]
        translationJs["translation.js"]
        en_us["en_us.js"]
        otherTranslation["otherTranslation.js"]
    end
    
    locale --> coreTranslation
    locale --> antdLocale
    locale --> translation
    translation --> translationJs
    translation --> en_us
    translation --> otherTranslation
```

Sources: [frontend/src/locale/antdLocale.js](), [frontend/src/locale/translation/translation.js](), [frontend/src/locale/translation/en_us.js](), [frontend/src/locale/coreTranslation.js](), [frontend/src/locale/translation/otherTranslation.js]()

### Language Files

Each language file contains a dictionary of translation keys and their corresponding translated text. Here's a snippet from the English translation file:

```javascript
const lang = {
  sign_up: 'Sign Up',
  manage_your_company_with: 'Manage Your Company With',
  all_in_one_tool: 'All In One Tool',
  // many more translations...
};
```

The translation keys are typically lowercase words separated by underscores and represent specific UI elements or messages.

Sources: [frontend/src/locale/translation/en_us.js]()

## Usage in Application

### Translation Flow Diagram

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant useLanguage as "useLanguage Hook"
    participant languages as "languages Object"
    participant lang as "Language File (e.g., en_us.js)"
    
    Component->>useLanguage: translate('key')
    useLanguage->>languages: Get current language translations
    languages->>lang: Retrieve specific language
    lang-->>languages: Return language dictionary
    languages-->>useLanguage: Return translations
    useLanguage-->>Component: Return translated text
```

Sources: [frontend/src/pages/Payment/index.jsx]()

### Component Integration

Components use the `useLanguage` hook to access translations. Example from the Payment component:

```jsx
import useLanguage from '@/locale/useLanguage';

export default function Payment() {
  const translate = useLanguage();
  
  // Using translations for column titles
  const dataTableColumns = [
    {
      title: translate('Number'),
      dataIndex: 'number',
    },
    {
      title: translate('Client'),
      dataIndex: ['client', 'name'],
    },
    // more columns...
  ];
  
  // Using translations for labels
  const Labels = {
    PANEL_TITLE: translate('payment'),
    DATATABLE_TITLE: translate('payment_list'),
    ADD_NEW_ENTITY: translate('add_new_payment'),
    ENTITY_NAME: translate('payment'),
  };
  
  // rest of component...
}
```

The `translate` function takes a key and returns the translated text for the current language.

Sources: [frontend/src/pages/Payment/index.jsx]()

## Translation Key Structure

The application uses a systematic approach to translation keys. Here's a breakdown of common key categories:

| Category | Example Keys | Purpose |
|----------|--------------|---------|
| User Interface | `sign_up`, `login`, `cancel` | Basic UI element labels |
| Entity Names | `invoice`, `payment`, `quote` | Names of business entities |
| Actions | `add_new_payment`, `record_payment` | User actions |
| Statuses | `paid`, `unpaid`, `pending` | Entity statuses |
| Form Fields | `first_name`, `last_name`, `email` | Form input labels |
| Countries | `united_states`, `france`, `germany` | Country names |

This categorization helps maintain consistency across the application and makes it easier to find specific translations.

Sources: [frontend/src/locale/translation/en_us.js]()

## Adding New Languages

To add a new language to the system, follow these steps:

1. Create a new language file in `frontend/src/locale/translation/` (e.g., `fr_fr.js` for French)
2. Copy the structure from `en_us.js` and translate the values
3. Import and add the new language in `translation.js`
4. Add the language code to the `coreTranslation` array in `coreTranslation.js`
5. Add the corresponding Ant Design locale in `antdLocale.js`

### Example of Adding a New Language

```mermaid
graph TD
    subgraph "Steps to Add New Language"
        step1["1. Create new language file\n(e.g., fr_fr.js)"]
        step2["2. Translate all keys"]
        step3["3. Import in translation.js"]
        step4["4. Add to coreTranslation.js"]
        step5["5. Add Ant Design locale"]
    end
    
    step1 --> step2 --> step3 --> step4 --> step5
```

Sources: [frontend/src/locale/translation/translation.js](), [frontend/src/locale/coreTranslation.js](), [frontend/src/locale/antdLocale.js]()

## Backend Integration

The internationalization system primarily exists in the frontend. The backend returns messages in a default language (English), and any localization happens on the client side.

Example of a backend controller response:

```javascript
return res.status(200).json({
  success: true,
  result: updateResult,
  message: 'Invoice created successfully',
});
```

To fully internationalize the application, error messages and response messages from the backend would also need to be translated, but this is not currently implemented.

Sources: [backend/src/controllers/appControllers/invoiceController/create.js](), [backend/src/controllers/appControllers/paymentController/create.js](), [backend/src/controllers/appControllers/quoteController/create.js]()

## Summary

The internationalization system in IDURAR ERP/CRM provides a flexible foundation for multilingual support. Currently, the system has English (US) as its primary language but is designed to easily accommodate additional languages. The combination of centralized translation files and the `useLanguage` hook creates a clean separation between the UI components and their textual content, making it straightforward to maintain and extend the system.

---

# Page: Routing System

# Routing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js)
- [frontend/src/apps/ErpApp.jsx](frontend/src/apps/ErpApp.jsx)
- [frontend/src/apps/Header/HeaderContainer.jsx](frontend/src/apps/Header/HeaderContainer.jsx)
- [frontend/src/apps/Navigation/NavigationContainer.jsx](frontend/src/apps/Navigation/NavigationContainer.jsx)
- [frontend/src/auth/auth.service.js](frontend/src/auth/auth.service.js)
- [frontend/src/pages/About.jsx](frontend/src/pages/About.jsx)
- [frontend/src/pages/Logout.jsx](frontend/src/pages/Logout.jsx)
- [frontend/src/redux/auth/actions.js](frontend/src/redux/auth/actions.js)
- [frontend/src/redux/auth/reducer.js](frontend/src/redux/auth/reducer.js)
- [frontend/src/redux/auth/types.js](frontend/src/redux/auth/types.js)
- [frontend/src/redux/store.js](frontend/src/redux/store.js)
- [frontend/src/router/AppRouter.jsx](frontend/src/router/AppRouter.jsx)
- [frontend/src/router/AuthRouter.jsx](frontend/src/router/AuthRouter.jsx)

</details>



## Introduction

The Routing System in IDURAR ERP/CRM handles navigation throughout the application, controlling which components are rendered based on URL paths and authentication status. This document describes how the routing architecture is implemented, including the separation between authenticated and unauthenticated routes, route configuration, and the integration with authentication mechanisms.

For information about the application's state management, see [State Management](#2.3).

## Routing Architecture Overview

The IDURAR ERP/CRM application uses React Router (v6) to manage navigation between different views. The routing system is divided into two main parts:

1. **AppRouter** - Handles authenticated routes for users who are logged in
2. **AuthRouter** - Handles public routes that don't require authentication

### Routing System Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        IdurarOs["IdurarOs.jsx"]
    end

    subgraph "Routing Components"
        AppRouter["AppRouter.jsx"]
        AuthRouter["AuthRouter.jsx"]
        PrivateRoute["PrivateRoute (Protected Routes)"]
        PublicRoute["PublicRoute (Unauthenticated Routes)"]
    end

    subgraph "Authentication State"
        AuthState["Redux Auth State"]
        LocalStorage["localStorage (auth)"]
    end

    subgraph "Route Types"
        AuthenticatedRoutes["Dashboard, Invoices, 
        Customers, etc."]
        UnauthenticatedRoutes["Login, Reset Password, 
        Forget Password"]
    end

    IdurarOs --> |"User logged in"| AppRouter
    IdurarOs --> |"User not logged in"| AuthRouter
    
    AppRouter --> PrivateRoute
    AuthRouter --> PublicRoute
    
    PrivateRoute --> AuthenticatedRoutes
    PublicRoute --> UnauthenticatedRoutes
    
    AuthState <--> LocalStorage
    PrivateRoute --> |"Check auth state"| AuthState
    PublicRoute --> |"Check auth state"| AuthState
```

Sources: [frontend/src/router/AppRouter.jsx:1-44](), [frontend/src/router/AuthRouter.jsx:1-25]()

## AppRouter - Main Application Routing

The `AppRouter` component serves as the central router for the authenticated part of the application. It dynamically loads routes from a configuration and handles application context changes based on the current path.

```mermaid
flowchart TD
    subgraph "AppRouter Component"
        Init["Initialize"]
        LoadRoutes["Load Routes from
        routes.js configuration"]
        GetCurrentPath["Get current path from
        useLocation()"]
        DetermineApp["Determine current app
        using getAppNameByPath()"]
        UpdateContext["Update app context
        with current app"]
        RenderRoutes["Render routes using
        useRoutes()"]
    end

    Init --> LoadRoutes
    LoadRoutes --> GetCurrentPath
    GetCurrentPath --> DetermineApp
    DetermineApp --> UpdateContext
    UpdateContext --> RenderRoutes
```

Sources: [frontend/src/router/AppRouter.jsx:1-44](), [frontend/src/apps/ErpApp.jsx:1-91]()

Key features of the AppRouter:

1. **Dynamic Route Loading**: Routes are loaded from a configuration file and transformed into a flat list.

2. **App Context Management**: The router updates the application context based on the current path, determining which application section is active.

3. **Path-to-App Mapping**: The `getAppNameByPath` function maps URL paths to specific application sections.

```javascript
// Example of how AppRouter determines which app is active based on the path
function getAppNameByPath(path) {
  for (let key in routes) {
    for (let i = 0; i < routes[key].length; i++) {
      if (routes[key][i].path === path) {
        return key;
      }
    }
  }
  // Return 'default' app if the path is not found
  return 'default';
}
```

Sources: [frontend/src/router/AppRouter.jsx:21-31]()

## AuthRouter - Authentication Routing

The `AuthRouter` component handles all authentication-related routes, including login, logout, password recovery, and password reset.

### AuthRouter Routes

| Route Path | Component | Description |
|------------|-----------|-------------|
| `/` | Login | Default route when unauthenticated |
| `/login` | Login | User login page |
| `/logout` | Navigate to Login | Redirects to login after logout |
| `/forgetpassword` | ForgetPassword | Password recovery page |
| `/resetpassword/:userId/:resetToken` | ResetPassword | Password reset page with parameters |
| `*` | NotFound | 404 page for undefined routes |

Sources: [frontend/src/router/AuthRouter.jsx:1-25]()

## Authentication Flow and Routing

The routing system is tightly integrated with the authentication mechanism, controlling which routes users can access based on their authentication status.

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant AuthRouter
    participant AppRouter
    participant Redux
    participant API

    User->>Browser: Navigate to application
    Browser->>Redux: Check authentication state
    
    alt User is not authenticated
        Redux->>AuthRouter: Render authentication routes
        User->>Browser: Enter credentials
        Browser->>API: Send login request
        API->>Browser: Return JWT token
        Browser->>Redux: Update auth state
        Redux->>Browser: Store in localStorage
        Browser->>AppRouter: Redirect to dashboard
    else User is authenticated
        Redux->>AppRouter: Render application routes
        User->>Browser: Navigate to /logout
        Browser->>Redux: Dispatch logout action
        Redux->>API: Send logout request
        API->>Browser: Confirm logout
        Redux->>Browser: Clear auth state
        Browser->>AuthRouter: Redirect to login
    end
```

Sources: [frontend/src/redux/auth/actions.js:1-158](), [frontend/src/auth/auth.service.js:1-108](), [frontend/src/pages/Logout.jsx:1-29]()

### Authentication State Management

The authentication state is managed through Redux and persisted in localStorage:

1. **Login Process**:
   - User credentials are sent to the backend via the auth service
   - Upon successful authentication, the backend returns a JWT token
   - The token is stored in the Redux store and localStorage
   - The user is redirected to the authenticated routes

2. **Logout Process**:
   - The logout action is dispatched to Redux
   - The auth state is cleared from Redux and localStorage
   - The backend is notified to invalidate the token
   - The user is redirected to the login page

Sources: [frontend/src/redux/auth/actions.js:5-31](), [frontend/src/redux/auth/actions.js:108-137]()

## Navigation Components

The routing system integrates with navigation components to provide a complete navigation experience:

### Sidebar Navigation

The `NavigationContainer` provides the main navigation menu for the application, generating menu items for different sections of the application.

```javascript
// Menu items structure in NavigationContainer
const items = [
  {
    key: 'dashboard',
    icon: <DashboardOutlined />,
    label: <Link to={'/'}>{translate('dashboard')}</Link>,
  },
  {
    key: 'customer',
    icon: <CustomerServiceOutlined />,
    label: <Link to={'/customer'}>{translate('customers')}</Link>,
  },
  // ... other menu items
];
```

Sources: [frontend/src/apps/Navigation/NavigationContainer.jsx:51-98]()

### Header Navigation

The `HeaderContainer` provides user-related navigation options in the application header, including a dropdown menu for profile settings, application settings, and logout.

```javascript
// Dropdown menu items in HeaderContainer
const items = [
  {
    label: <ProfileDropdown className="headerDropDownMenu" />,
    key: 'ProfileDropdown',
  },
  // ... other dropdown items
  {
    icon: <LogoutOutlined />,
    key: 'logout',
    label: <Link to={'/logout'}>{translate('logout')}</Link>,
  },
];
```

Sources: [frontend/src/apps/Header/HeaderContainer.jsx:53-85]()

## Responsive Routing Layout

The routing system works in conjunction with responsive layouts to provide an optimal user experience on different devices:

```mermaid
graph TD
    subgraph "Layout System"
        ErpLayout["ErpLayout"]
        Navigation["NavigationContainer"]
        Header["HeaderContent"]
        Content["Content Area"]
        AppRouter["AppRouter"]
    end

    subgraph "Device Detection"
        Responsive["useResponsive hook"]
        IsMobile["isMobile flag"]
    end

    ErpLayout --> Navigation
    ErpLayout --> Header
    ErpLayout --> Content
    Content --> AppRouter
    
    Responsive --> IsMobile
    IsMobile --> |"Affects layout"| Navigation
    IsMobile --> |"Affects layout"| Content
```

Sources: [frontend/src/apps/ErpApp.jsx:56-86](), [frontend/src/apps/Navigation/NavigationContainer.jsx:33-37]()

## Backend Authentication and Routing

The backend supports the routing system by providing authentication endpoints that generate and validate JWT tokens:

1. **Login Endpoint**: Authenticates users and generates JWT tokens
2. **Logout Endpoint**: Invalidates JWT tokens
3. **Token Validation Middleware**: Validates tokens for protected routes

### JWT Token Validation

For protected routes, the backend uses middleware to validate JWT tokens:

```javascript
// Token validation process
const verified = jwt.verify(token, process.env[jwtSecret]);
// If token is valid, user information is attached to the request
req[reqUserName] = user;
```

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js:22-57]()

## Conclusion

The routing system in IDURAR ERP/CRM provides a comprehensive solution for navigation throughout the application. It separates authenticated and unauthenticated routes, integrates with the authentication system, and provides responsive navigation components. The use of React Router v6 enables declarative routing with support for nested routes, path parameters, and redirects.

This architectural approach makes the application maintainable and scalable, allowing new routes to be added easily without modifying the core routing logic.

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/AutoCompleteAsync/index.jsx](frontend/src/components/AutoCompleteAsync/index.jsx)
- [frontend/src/components/SearchItem/index.jsx](frontend/src/components/SearchItem/index.jsx)
- [frontend/src/pages/Dashboard.jsx](frontend/src/pages/Dashboard.jsx)
- [frontend/src/redux/crud/actions.js](frontend/src/redux/crud/actions.js)
- [frontend/src/redux/erp/actions.js](frontend/src/redux/erp/actions.js)
- [frontend/src/redux/erp/reducer.js](frontend/src/redux/erp/reducer.js)

</details>



## Purpose and Scope

This document details the Redux-based state management system in the IDURAR ERP/CRM application. It covers the state structure, action creators, reducers, and component integration patterns. For information about how the frontend communicates with the backend API, see [API Communication](#2.4).

## Redux Architecture Overview

The application uses Redux to manage state with a modular approach. The state is divided into several domains, with the primary ones being:

1. ERP state - Manages business entities (invoices, quotes, payments)
2. CRUD state - Handles generic CRUD operations
3. Auth state - Manages authentication
4. Settings state - Manages application configuration

```mermaid
graph TD
    subgraph "Redux Store"
        erpState["ERP State"]
        crudState["CRUD State"]
        authState["Auth State"]
        settingsState["Settings State"]
    end
    
    subgraph "Action Creators"
        erpActions["erp.js Actions"]
        crudActions["crud.js Actions"]
        authActions["Auth Actions"]
        settingsActions["Settings Actions"]
    end
    
    subgraph "API Communication"
        request["request.js"]
        Backend["Backend API"]
    end
    
    subgraph "Components"
        ERPComponents["ERP Components"]
        CRUDComponents["CRUD Components"]
        AuthComponents["Auth Components"]
        SettingsComponents["Settings Components"]
    end
    
    ERPComponents -->|"dispatch"| erpActions
    CRUDComponents -->|"dispatch"| crudActions
    AuthComponents -->|"dispatch"| authActions
    SettingsComponents -->|"dispatch"| settingsActions
    
    erpActions -->|"API call"| request
    crudActions -->|"API call"| request
    authActions -->|"API call"| request
    settingsActions -->|"API call"| request
    
    request -->|"HTTP request"| Backend
    Backend -->|"HTTP response"| request
    
    erpActions -->|"dispatch action"| erpState
    crudActions -->|"dispatch action"| crudState
    authActions -->|"dispatch action"| authState
    settingsActions -->|"dispatch action"| settingsState
    
    erpState -->|"state update"| ERPComponents
    crudState -->|"state update"| CRUDComponents
    authState -->|"state update"| AuthComponents
    settingsState -->|"state update"| SettingsComponents
```

Sources: [frontend/src/redux/erp/actions.js](), [frontend/src/redux/crud/actions.js]()

## State Structure

### ERP State Structure

The ERP state is managed by the `erpReducer` and follows a consistent pattern for all operations.

```mermaid
graph TD
    subgraph "ERP State"
        current["current: { result }"]
        list["list: { 
            result: { items, pagination },
            isLoading, 
            isSuccess 
        }"]
        create["create: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
        update["update: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
        delete["delete: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
        read["read: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
        recordPayment["recordPayment: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
        search["search: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
        summary["summary: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
        mail["mail: { 
            result, 
            isLoading, 
            isSuccess 
        }"]
    end
```

Sources: [frontend/src/redux/erp/reducer.js:1-68]()

## Action Creators

### ERP Actions

The ERP module provides these action creators:

| Action | Purpose | Parameters | File Location |
|--------|---------|------------|--------------|
| `resetState` | Reset entire state | none | [erp/actions.js:5-9]() |
| `resetAction` | Reset specific action state | `{ actionType }` | [erp/actions.js:10-18]() |
| `currentItem` | Set current item | `{ data }` | [erp/actions.js:19-26]() |
| `currentAction` | Set current action | `{ actionType, data }` | [erp/actions.js:27-35]() |
| `list` | Fetch list of items | `{ entity, options }` | [erp/actions.js:36-68]() |
| `create` | Create new item | `{ entity, jsonData }` | [erp/actions.js:69-97]() |
| `recordPayment` | Record payment | `{ entity, jsonData }` | [erp/actions.js:98-126]() |
| `read` | Read single item | `{ entity, id }` | [erp/actions.js:127-155]() |
| `update` | Update item | `{ entity, id, jsonData }` | [erp/actions.js:156-184]() |
| `delete` | Delete item | `{ entity, id }` | [erp/actions.js:186-214]() |
| `search` | Search for items | `{ entity, options }` | [erp/actions.js:216-239]() |
| `summary` | Get summary | `{ entity, options }` | [erp/actions.js:242-266]() |
| `mail` | Send email | `{ entity, jsonData }` | [erp/actions.js:268-292]() |
| `convert` | Convert entity | `{ entity, id }` | [erp/actions.js:294-298]() |

Sources: [frontend/src/redux/erp/actions.js]()

### CRUD Actions

The CRUD module provides similar but more generic action creators:

| Action | Purpose | Parameters | File Location |
|--------|---------|------------|--------------|
| `resetState` | Reset entire state | `props = {}` | [crud/actions.js:5-11]() |
| `resetAction` | Reset specific action state | `{ actionType }` | [crud/actions.js:12-20]() |
| `currentItem` | Set current item | `{ data }` | [crud/actions.js:21-28]() |
| `currentAction` | Set current action | `{ actionType, data }` | [crud/actions.js:29-37]() |
| `list` | Fetch list of items | `{ entity, options }` | [crud/actions.js:38-70]() |
| `create` | Create new item | `{ entity, jsonData, withUpload }` | [crud/actions.js:71-104]() |
| `read` | Read single item | `{ entity, id }` | [crud/actions.js:105-133]() |
| `update` | Update item | `{ entity, id, jsonData, withUpload }` | [crud/actions.js:134-168]() |
| `delete` | Delete item | `{ entity, id }` | [crud/actions.js:170-198]() |
| `search` | Search for items | `{ entity, options }` | [crud/actions.js:200-224]() |

Sources: [frontend/src/redux/crud/actions.js]()

## Action Type Flow

All actions follow a consistent pattern for handling asynchronous operations:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant ActionCreator as "Action Creator"
    participant Middleware as "Redux Middleware"
    participant API as "request.js API Client"
    participant Backend as "Backend API"
    participant Reducer as "Reducer"
    participant Store as "Redux Store"
    
    Component->>ActionCreator: Call action creator (e.g., erp.list)
    ActionCreator->>Middleware: Dispatch REQUEST_LOADING
    Middleware->>Reducer: Forward action
    Reducer->>Store: Update state (isLoading: true)
    Store-->>Component: Notify of state change
    
    ActionCreator->>API: Make API request via request.js
    API->>Backend: HTTP request
    Backend-->>API: HTTP response
    API-->>ActionCreator: Response data
    
    alt Success Case
        ActionCreator->>Middleware: Dispatch REQUEST_SUCCESS with payload
        Middleware->>Reducer: Forward action
        Reducer->>Store: Update state (result, isSuccess: true, isLoading: false)
        
        opt Update Current Item
            ActionCreator->>Middleware: Dispatch CURRENT_ITEM with data
            Middleware->>Reducer: Forward action
            Reducer->>Store: Update current item
        end
    else Failure Case
        ActionCreator->>Middleware: Dispatch REQUEST_FAILED
        Middleware->>Reducer: Forward action
        Reducer->>Store: Update state (isSuccess: false, isLoading: false)
    end
    
    Store-->>Component: Notify of state change
    Component->>Store: Get updated state via useSelector
```

Sources: [frontend/src/redux/erp/actions.js:36-68](), [frontend/src/redux/erp/actions.js:69-97](), [frontend/src/redux/crud/actions.js:38-70]()

## Reducer Operation

The reducer responds to dispatched actions and updates the state accordingly:

```mermaid
graph TD
    subgraph "Action Types"
        RESET_STATE["RESET_STATE"]
        CURRENT_ITEM["CURRENT_ITEM"]
        REQUEST_LOADING["REQUEST_LOADING"]
        REQUEST_FAILED["REQUEST_FAILED"]
        REQUEST_SUCCESS["REQUEST_SUCCESS"]
        CURRENT_ACTION["CURRENT_ACTION"]
        RESET_ACTION["RESET_ACTION"]
    end
    
    subgraph "Reducer Logic"
        action["Incoming Action"] --> typeSwitch["switch(action.type)"]
        typeSwitch --> resetState["Reset entire state to INITIAL_STATE"]
        typeSwitch --> currentItem["Update current.result"]
        typeSwitch --> requestLoading["Set [keyState].isLoading = true"]
        typeSwitch --> requestFailed["Set [keyState].isLoading = false, isSuccess = false"]
        typeSwitch --> requestSuccess["Set [keyState].result = payload, isLoading = false, isSuccess = true"]
        typeSwitch --> currentAction["Update [keyState].current"]
        typeSwitch --> resetAction["Reset [keyState] to INITIAL_STATE[keyState]"]
    end
    
    RESET_STATE --> resetState
    CURRENT_ITEM --> currentItem
    REQUEST_LOADING --> requestLoading
    REQUEST_FAILED --> requestFailed
    REQUEST_SUCCESS --> requestSuccess
    CURRENT_ACTION --> currentAction
    RESET_ACTION --> resetAction
```

Sources: [frontend/src/redux/erp/reducer.js:70-126]()

## Component Integration with State

Components consume the Redux state using React-Redux hooks, primarily `useSelector` and `useDispatch`.

### SearchItem Component

The `SearchItem` component demonstrates integration with the CRUD state:

```mermaid
graph TD
    subgraph "SearchItem Component"
        search["SearchItem"]
        selector["useSelector(selectSearchedItems)"]
        dispatch["useDispatch()"]
        searchAction["crud.search({ entity, options })"]
        result["Search Results Display"]
    end
    
    subgraph "Redux State"
        crudState["CRUD State"]
        searchState["crudState.search"]
    end
    
    search --> selector
    search --> dispatch
    selector --> searchState
    dispatch --> searchAction
    searchAction --> crudState
    crudState --> searchState
    searchState --> result
    
    subgraph "Component-specific State"
        selectOptions["selectOptions State"]
        currentValue["currentValue State"]
        debounce["useDebounce Hook"]
    end
    
    search --> selectOptions
    search --> currentValue
    search --> debounce
    debounce --> searchAction
```

Sources: [frontend/src/components/SearchItem/index.jsx:8-90]()

### AutoCompleteAsync Component

The `AutoCompleteAsync` component uses a custom `useOnFetch` hook to handle API communication:

```mermaid
graph TD
    subgraph "AutoCompleteAsync Component"
        autoComplete["AutoCompleteAsync"]
        onFetch["useOnFetch Hook"]
        asyncSearch["asyncSearch(options)"]
        requestSearch["request.search({ entity, options })"]
        debounce["useDebounce Hook"]
    end
    
    subgraph "Component-specific State"
        selectOptions["selectOptions State"]
        currentValue["currentValue State"]
        searchValue["valToSearch State"]
        debouncedValue["debouncedValue State"]
    end
    
    autoComplete --> onFetch
    autoComplete --> asyncSearch
    asyncSearch --> requestSearch
    
    autoComplete --> selectOptions
    autoComplete --> currentValue
    autoComplete --> searchValue
    autoComplete --> debouncedValue
    
    searchValue --> debounce
    debounce --> debouncedValue
    debouncedValue --> asyncSearch
    onFetch --> selectOptions
```

Sources: [frontend/src/components/AutoCompleteAsync/index.jsx:1-145]()

## Advanced Patterns in State Management

### Handling Form State with Redux 

Form components use Redux state to manage both data retrieval and update operations. For example:

1. When editing an entity, the form component uses the `erp.read` or `crud.read` action to load data
2. Form values are controlled by local state or a form library
3. Upon submission, the form dispatches `erp.update` or `crud.update` 
4. Loading states from Redux determine UI indicators (spinners, disabled buttons)

### Debouncing API Requests

To avoid excessive API calls for search inputs, the application implements debouncing:

```mermaid
graph LR
    subgraph "Search Input Flow"
        input["User Input"]
        localState["Component State"]
        debounce["useDebounce Hook"]
        debouncedValue["Debounced Value"]
        apiCall["API Call"]
    end
    
    input --> localState
    localState --> debounce
    debounce -->|"After 500ms"| debouncedValue
    debouncedValue --> apiCall
```

Sources: [frontend/src/components/AutoCompleteAsync/index.jsx:55-62](), [frontend/src/components/SearchItem/index.jsx:34-40]()

## Table of State Operations

The following table shows how different components typically interact with the state management system:

| Component Type | Common Actions | State Elements Used |
|----------------|----------------|---------------------|
| List Views | `erp.list`, `crud.list` | `list.result.items`, `list.result.pagination`, `list.isLoading` |
| Details Views | `erp.read`, `crud.read` | `read.result`, `read.isLoading`, `current.result` |
| Creation Forms | `erp.create`, `crud.create` | `create.isLoading`, `create.isSuccess` |
| Edit Forms | `erp.update`, `crud.update` | `update.isLoading`, `update.isSuccess`, `current.result` |
| Search Components | `erp.search`, `crud.search` | `search.result`, `search.isLoading` |
| Dashboard | `erp.summary` | `summary.result`, `summary.isLoading` |

Sources: [frontend/src/redux/erp/actions.js](), [frontend/src/redux/crud/actions.js]()

## Conclusion

The IDURAR ERP/CRM system implements a standardized Redux-based state management approach that follows consistent patterns for all entity operations. This provides a predictable data flow throughout the application and simplifies component integration through standardized action creators and reducers.

The system separates domain-specific ERP operations from general CRUD functionality while maintaining a consistent API for both, enabling both specialized business logic and generic data operations to coexist within the same state management architecture.

---

# Page: API Communication

# API Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/SelectAsync/index.jsx](frontend/src/components/SelectAsync/index.jsx)
- [frontend/src/components/SelectTag/index.jsx](frontend/src/components/SelectTag/index.jsx)
- [frontend/src/config/serverApiConfig.js](frontend/src/config/serverApiConfig.js)
- [frontend/src/modules/ErpPanelModule/ReadItem.jsx](frontend/src/modules/ErpPanelModule/ReadItem.jsx)
- [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](frontend/src/modules/ErpPanelModule/UpdateItem.jsx)
- [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx](frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx)
- [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx](frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx)
- [frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx](frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx)
- [frontend/src/pages/Invoice/index.jsx](frontend/src/pages/Invoice/index.jsx)
- [frontend/src/pages/Quote/index.jsx](frontend/src/pages/Quote/index.jsx)
- [frontend/src/request/errorHandler.js](frontend/src/request/errorHandler.js)
- [frontend/src/request/request.js](frontend/src/request/request.js)
- [frontend/vite.config.js](frontend/vite.config.js)

</details>



This document describes the API communication layer in the IDURAR ERP/CRM system, detailing how the frontend application communicates with the backend API. This layer is responsible for handling all HTTP requests, managing authentication tokens, processing responses, and error handling.

For information on state management, see [State Management](#2.3). For information on authentication, see [Authentication System](#3.1).

## API Configuration

The system uses configuration values to determine API endpoints based on the current environment. These configurations are defined in the server API configuration file.

```mermaid
graph TD
    subgraph "API Configuration"
        ServerApiConfig["serverApiConfig.js"]
        EnvironmentVars["Environment Variables"]
        APIBaseURL["API_BASE_URL"]
        BaseURL["BASE_URL"]
        DownloadBaseURL["DOWNLOAD_BASE_URL"]
        AccessTokenName["ACCESS_TOKEN_NAME"]
    end

    EnvironmentVars --> ServerApiConfig
    ServerApiConfig --> APIBaseURL
    ServerApiConfig --> BaseURL
    ServerApiConfig --> DownloadBaseURL
    ServerApiConfig --> AccessTokenName

    subgraph "API Usage"
        RequestModule["request.js"]
        Components["React Components"]
    end

    APIBaseURL --> RequestModule
    AccessTokenName --> RequestModule
    Components --> RequestModule
```

The system determines API endpoints based on the current environment:
- In production: Uses the backend server URL from environment variables
- In development: Uses localhost:8888 by default or remote server if configured

Key configuration variables:
- `API_BASE_URL`: Base URL for all API requests
- `BASE_URL`: Base URL for the backend server
- `DOWNLOAD_BASE_URL`: Base URL for downloadable resources
- `ACCESS_TOKEN_NAME`: Name of the authentication token

Sources: [frontend/src/config/serverApiConfig.js:1-24]()

## Request Module Architecture

The request module serves as a centralized API client that handles all HTTP communication with the backend. It wraps Axios to provide consistent request handling, error management, and authentication.

```mermaid
graph TD
    subgraph "Request Module"
        Request["request.js"]
        IncludeToken["includeToken()"]
        ErrorHandler["errorHandler.js"]
        SuccessHandler["successHandler.js"]
    end

    subgraph "API Methods"
        Create["create()"]
        Read["read()"]
        Update["update()"]
        Delete["delete()"]
        Search["search()"]
        Filter["filter()"]
        List["list()"]
        Upload["upload()"]
        Mail["mail()"]
        Convert["convert()"]
    end

    subgraph "Component Usage"
        Components["React Components"]
        ReduxActions["Redux Actions"]
    end

    Components --> ReduxActions
    ReduxActions --> Request
    
    Request --> IncludeToken
    Request --> Create
    Request --> Read
    Request --> Update
    Request --> Delete
    Request --> Search
    Request --> Filter
    Request --> List
    Request --> Upload
    Request --> Mail
    Request --> Convert
    
    Create --> ErrorHandler
    Read --> ErrorHandler
    Update --> ErrorHandler
    Delete --> ErrorHandler
    
    Create --> SuccessHandler
    Read --> SuccessHandler
    Update --> SuccessHandler
    Delete --> SuccessHandler
```

The request module provides a comprehensive set of methods for interacting with the backend API:

| Method | Purpose | API Endpoint Pattern |
|--------|---------|----------------------|
| `create` | Create new resources | `{entity}/create` |
| `createAndUpload` | Create with file upload | `{entity}/create` |
| `read` | Retrieve a single resource | `{entity}/read/{id}` |
| `update` | Update an existing resource | `{entity}/update/{id}` |
| `updateAndUpload` | Update with file upload | `{entity}/update/{id}` |
| `delete` | Delete a resource | `{entity}/delete/{id}` |
| `filter` | Filter resources | `{entity}/filter` |
| `search` | Search resources | `{entity}/search` |
| `list` | List resources (paginated) | `{entity}/list` |
| `listAll` | List all resources | `{entity}/listAll` |
| `mail` | Send email for a resource | `{entity}/mail` |
| `convert` | Convert resource (e.g., quote to invoice) | `{entity}/convert/{id}` |

Sources: [frontend/src/request/request.js:1-302]()

## Request Flow

The following diagram illustrates how a typical API request flows through the system:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Redux as "Redux Action"
    participant Request as "request.js"
    participant Auth as "Authentication"
    participant Axios as "Axios"
    participant API as "Backend API"
    participant Error as "errorHandler.js"
    participant Success as "successHandler.js"

    Component->>Redux: Dispatch action
    Redux->>Request: Call request method
    Request->>Auth: includeToken()
    Auth-->>Request: Add auth token to request
    Request->>Axios: Make HTTP request
    Axios->>API: Send request to backend
    
    alt Successful response
        API-->>Axios: Return response data
        Axios-->>Request: Forward response
        Request->>Success: Process success
        Success-->>Request: Return formatted data
        Request-->>Redux: Return result
        Redux-->>Component: Update state
    else Error response
        API-->>Axios: Return error
        Axios-->>Request: Forward error
        Request->>Error: Process error
        Error-->>Request: Return error data
        Request-->>Redux: Return error
        Redux-->>Component: Update state with error
    end
```

### Authentication Token Handling

Before making any request, the system includes the authentication token in the request headers:

1. The `includeToken()` function in `request.js` retrieves the authentication token from Redux persistence store
2. It sets the Authorization header with the Bearer token
3. This ensures all API requests include proper authentication

Sources: [frontend/src/request/request.js:16-25]()

## Error Handling

The error handler module provides comprehensive error handling for all API requests, including:

- Network connectivity issues
- Authentication errors (JWT expiration)
- Server errors with appropriate user feedback
- Input validation errors

The system displays error notifications to users when API requests fail, with context-appropriate messages.

```mermaid
flowchart TD
    subgraph "Error Handler Flow"
        Start["Error Received"]
        CheckNetwork["Check Network Connectivity"]
        CheckResponse["Check Response Exists"]
        CheckJWT["Check JWT Expiration"]
        CheckStatusCode["Process HTTP Status Code"]
        DisplayError["Display Error Notification"]
        ReturnError["Return Error Data"]
    end

    Start --> CheckNetwork
    
    CheckNetwork -->|"No Internet"| DisplayError
    CheckNetwork -->|"Has Internet"| CheckResponse
    
    CheckResponse -->|"No Response"| DisplayError
    CheckResponse -->|"Has Response"| CheckJWT
    
    CheckJWT -->|"JWT Expired"| LogoutUser["Logout User"]
    CheckJWT -->|"JWT Valid"| CheckStatusCode
    
    CheckStatusCode --> DisplayError
    DisplayError --> ReturnError
```

Key error handling features:
- Network connectivity detection
- JWT token expiration handling with automatic logout
- HTTP status code-based error messages
- Customizable notification duration and appearance

Sources: [frontend/src/request/errorHandler.js:1-104]()

## Component Integration

The request module is used throughout the application in various components and modules. Here's how components typically interact with the API:

### Direct API Calls

Some components make direct API calls using the request module:

```mermaid
flowchart LR
    subgraph "Component Level API Usage"
        SelectAsync["SelectAsync Component"]
        Request["request.js"]
        Backend["Backend API"]
    end

    SelectAsync --"request.list()"-->Request
    Request--"HTTP Request"-->Backend
    Backend--"Response Data"-->Request
    Request--"Processed Data"-->SelectAsync
```

For example, the `SelectAsync` component uses `request.list()` to fetch data for select options:

Sources: [frontend/src/components/SelectAsync/index.jsx:1-100]()

### Redux Action Integration

Most API communication is orchestrated through Redux actions, which use the request module to make API calls:

```mermaid
flowchart TD
    subgraph "Redux-based API Communication"
        ErpComponent["ERP Component"]
        ErpActions["ERP Actions"]
        Request["request.js"]
        Backend["Backend API"]
        Reducers["Redux Reducers"]
    end

    ErpComponent--"dispatch(erp.update())"-->ErpActions
    ErpActions--"request.update()"-->Request
    Request--"HTTP PATCH"-->Backend
    Backend--"Response"-->Request
    Request--"Processed Data"-->ErpActions
    ErpActions--"Action Payload"-->Reducers
    Reducers--"Updated State"-->ErpComponent
```

This pattern is seen in components like `UpdateItem`:

Sources: [frontend/src/modules/ErpPanelModule/UpdateItem.jsx:98-104]()

## Common API Usage Patterns

### CRUD Operations

The system follows consistent patterns for CRUD operations across different entities (invoice, quote, payment, etc.):

1. **Create**: Components dispatch actions that call `request.create()` with entity data
2. **Read**: Components dispatch actions that call `request.read()` with entity ID
3. **Update**: Components dispatch actions that call `request.update()` with entity ID and updated data
4. **Delete**: Components dispatch actions that call `request.delete()` with entity ID

### Example: Reading an Invoice

When viewing an invoice, the system:
1. Dispatches an action to fetch the invoice data
2. The action uses `request.read()` to get the data from the API
3. On success, updates the Redux store with the retrieved data
4. Component re-renders with the data

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:70-134]()

### Data Table Integration

Data tables (e.g., invoice list, quote list) use the request module for:
- Fetching paginated lists with sorting and filtering
- Searching records
- Performing batch operations

Sources: [frontend/src/pages/Invoice/index.jsx:1-105](), [frontend/src/pages/Quote/index.jsx:1-97]()

## File Upload and Download

The system supports file uploads and downloads through specialized API methods:

### File Uploads

For file uploads, the system:
1. Uses `createAndUpload()` or `updateAndUpload()` methods
2. Sets the Content-Type header to 'multipart/form-data'
3. Processes form data including files
4. Handles upload progress and errors

### File Downloads

For downloading files (e.g., PDF invoices):
1. Uses the DOWNLOAD_BASE_URL configuration
2. Constructs the download URL based on entity and ID
3. Opens the download in a new browser tab

Example:
```javascript
window.open(`${DOWNLOAD_BASE_URL}${entity}/${entity}-${currentErp._id}.pdf`, '_blank');
```

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:152-163]()

## Advanced Operations

The system supports several advanced API operations:

### Converting Documents

Converting quotes to invoices:
1. Uses the `convert()` API method
2. Passes the entity type ('quote') and ID
3. Handles the conversion response

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:174-183]()

### Sending Emails

Sending documents via email:
1. Uses the `mail()` API method
2. Passes the entity ID and any additional data
3. Displays loading state during sending
4. Handles success/error notifications

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:164-173]()

## Development and Production Environments

The system handles different environments through Vite configuration and environment variables:

- Local development: Uses a proxy to redirect API requests to the local backend server
- Remote development: Can be configured to use a remote backend server
- Production: Uses the configured production backend URLs

This configuration ensures consistent API communication across all environments while allowing for flexible development setups.

Sources: [frontend/vite.config.js:1-35]()

## Summary

The API communication layer in IDURAR ERP/CRM provides a robust and consistent approach to backend interaction. It abstracts away the complexities of HTTP requests, authentication, and error handling, allowing components to focus on business logic. The centralized request module ensures all API calls follow the same patterns and receive consistent error handling.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/.env](backend/.env)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [backend/src/public/uploads/setting/company-logo.png](backend/src/public/uploads/setting/company-logo.png)
- [backend/src/utils/currency.js](backend/src/utils/currency.js)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [frontend/vite.config.js](frontend/vite.config.js)
- [image.png](image.png)

</details>



This document provides a comprehensive overview of the IDURAR ERP/CRM backend architecture. It explains the server-side components, their interactions, and overall design. For information about the frontend architecture, see [Frontend Architecture](#2).

## Purpose and Technology Stack

The IDURAR backend is built using the MERN stack (MongoDB, Express.js, Node.js) minus the React part which is handled by the frontend. It provides a RESTful API for the frontend application and handles all business logic, data storage, authentication, and external service integrations.

The main technologies used include:

| Technology | Purpose |
|------------|---------|
| Node.js | JavaScript runtime environment |
| Express.js | Web application framework |
| MongoDB | NoSQL database |
| Mongoose | MongoDB object modeling |
| JWT | Authentication |
| bcrypt.js | Password hashing |
| html-pdf | PDF generation |
| express-fileupload | File upload handling |
| Resend | Email service integration |
| AWS SDK | S3 storage integration (optional) |

Sources: [backend/package.json:12-42]()

## Server Architecture

### Overall Structure

The backend follows a modular architecture with clear separation of concerns:

```mermaid
graph TD
    subgraph "Express Server"
        app["app.js"]
    end
    
    subgraph "Routes"
        coreRoutes["Core Routes"]
        erpRoutes["ERP Routes"]
        appRoutes["App Routes"]
        authRoutes["Auth Routes"]
        downloadRoutes["Download Routes"]
    end
    
    subgraph "Controllers"
        authControllers["Auth Controllers"]
        erpControllers["ERP Controllers"]
        appControllers["App Controllers"]
        coreControllers["Core Controllers"]
    end
    
    subgraph "Middleware"
        authMiddleware["Auth Middleware"]
        pdfController["PDF Controller"]
        errorHandler["Error Handler"]
        uploadMiddleware["Upload Middleware"]
        rateLimiter["Rate Limiter"]
    end
    
    subgraph "Models"
        Admin["Admin Model"]
        Invoice["Invoice Model"]
        Quote["Quote Model"]
        Payment["Payment Model"]
        Client["Client Model"]
        UserPassword["UserPassword Model"]
        Setting["Setting Model"]
    end
    
    app --> coreRoutes
    app --> erpRoutes
    app --> appRoutes
    app --> authRoutes
    app --> downloadRoutes
    
    coreRoutes --> coreControllers
    erpRoutes --> erpControllers
    appRoutes --> appControllers
    authRoutes --> authControllers
    
    authRoutes --> authMiddleware
    downloadRoutes --> pdfController
    app --> rateLimiter
    app --> errorHandler
    app --> uploadMiddleware
    
    authControllers --> Admin
    authControllers --> UserPassword
    
    erpControllers --> Invoice
    erpControllers --> Quote
    erpControllers --> Payment
    erpControllers --> Client
    
    coreControllers --> Admin
    coreControllers --> Setting
```

Sources: [backend/package.json:12-42](), [backend/.env:1-8]()

### Configuration

The server is configured using environment variables defined in the `.env` file, which include:

| Variable | Purpose |
|----------|---------|
| DATABASE | MongoDB connection string |
| JWT_SECRET | Secret key for JWT token generation |
| NODE_ENV | Environment mode (production/development) |
| RESEND_API | API key for email service |
| OPENAI_API_KEY | API key for OpenAI integration |
| PUBLIC_SERVER_FILE | File server path |

Sources: [backend/.env:1-8]()

## Request Flow

The following diagram illustrates how a typical request flows through the system:

```mermaid
sequenceDiagram
    participant Client
    participant Express as "Express Server"
    participant Middleware
    participant Router as "Route Handler"
    participant Controller
    participant Model
    participant MongoDB
    participant ExternalService as "External Service"

    Client->>Express: HTTP Request
    Express->>Middleware: Pass through middleware
    Note right of Middleware: Authentication, Rate limiting, Body parsing
    Middleware->>Router: Route to appropriate handler
    Router->>Controller: Execute controller method
    Controller->>Model: Data operations
    Model->>MongoDB: Query database
    MongoDB-->>Model: Return data
    Model-->>Controller: Processed data
    opt External Service Call
        Controller->>ExternalService: API call (PDF, Email, etc.)
        ExternalService-->>Controller: Service response
    end
    Controller-->>Router: Controller response
    Router-->>Express: Formatted response
    Express-->>Client: HTTP Response
```

Sources: [backend/package.json:12-42]()

## API Structure

The API follows a RESTful design pattern and is organized into several route groups:

### Authentication Routes

Handle user authentication, registration, and password management:
- Login
- Register
- Reset password
- Change password

### ERP Routes

Core business functionality:
- Invoice management (create, read, update, delete)
- Quote management
- Payment processing
- Client management

### Core Routes

System administration and configuration:
- User management
- Settings management
- Dashboard data

### Download Routes

Handles generation and downloading of files:
- PDF generation for invoices, quotes
- Document downloads

### App Routes

Miscellaneous application routes:
- Search functionality
- Utility endpoints

Sources: [backend/package.json:12-42]()

## Data Models

The backend uses Mongoose to define data models that map to MongoDB collections:

```mermaid
erDiagram
    Admin {
        string email
        string password
        string name
        string surname
        string photo
        date createdAt
        date updatedAt
    }
    
    UserPassword {
        string email
        string password
        string resetCode
        date resetPasswordExpires
    }
    
    Setting {
        string company_name
        string company_address
        string company_email
        string company_phone
        string company_logo
        string currency
        string language
    }
    
    Client {
        string name
        string email
        string phone
        string address
        date createdAt
        date updatedAt
    }
    
    Invoice {
        string number
        date date
        ObjectId client
        array items
        number subTotal
        number taxRate
        number taxAmount
        number total
        string status
        date createdAt
        date updatedAt
    }
    
    Quote {
        string number
        date date
        ObjectId client
        array items
        number subTotal
        number taxRate
        number taxAmount
        number total
        string status
        date createdAt
        date updatedAt
    }
    
    Payment {
        string number
        date date
        ObjectId client
        ObjectId invoice
        number amount
        string method
        string status
        date createdAt
        date updatedAt
    }
    
    Admin ||--o{ Invoice : creates
    Admin ||--o{ Quote : creates
    Admin ||--o{ Payment : records
    Client ||--o{ Invoice : receives
    Client ||--o{ Quote : receives
    Client ||--o{ Payment : makes
    Invoice ||--o{ Payment : has
```

Sources: [backend/package.json:12-42]()

## Core Subsystems

### Authentication System

The authentication system uses JWT (JSON Web Tokens) for secure authentication:

```mermaid
sequenceDiagram
    participant Client
    participant AuthRoutes as "Auth Routes"
    participant AuthController as "Auth Controller"
    participant AdminModel as "Admin Model"
    participant JWTService as "JWT Service"
    participant PasswordService as "Password Service"

    Client->>AuthRoutes: Login Request with Credentials
    AuthRoutes->>AuthController: Forward credentials
    AuthController->>AdminModel: Find user by email
    AdminModel-->>AuthController: Return user data
    AuthController->>PasswordService: Verify password
    PasswordService-->>AuthController: Password verification result
    
    alt Invalid Credentials
        AuthController-->>AuthRoutes: Authentication Error
        AuthRoutes-->>Client: 401 Unauthorized
    else Valid Credentials
        AuthController->>JWTService: Generate JWT token
        JWTService-->>AuthController: JWT token
        AuthController-->>AuthRoutes: User data with token
        AuthRoutes-->>Client: 200 OK with token
    end
    
    Note right of Client: For protected routes
    Client->>AuthRoutes: Request with JWT token
    AuthRoutes->>JWTService: Verify token
    
    alt Invalid Token
        JWTService-->>AuthRoutes: Verification failed
        AuthRoutes-->>Client: 401 Unauthorized
    else Valid Token
        JWTService-->>AuthRoutes: Decoded token data
        AuthRoutes->>AuthController: Process authenticated request
        AuthController-->>AuthRoutes: Response data
        AuthRoutes-->>Client: 200 OK with data
    end
```

The system uses bcryptjs for password hashing and JWT for token generation and verification. The authentication flow includes:

1. User login with email/password
2. Server validates credentials against the Admin model
3. On successful authentication, a JWT token is generated
4. Token is stored by the client and sent with subsequent requests
5. Protected routes validate the token before processing

Sources: [backend/package.json:12-42](), [backend/.env:4]()

### File Handling System

```mermaid
graph TD
    subgraph "File Operations"
        Upload["Upload Process"]
        Storage["Storage System"]
        PDFGeneration["PDF Generation"]
        Download["Download Process"]
    end
    
    subgraph "Components"
        ExpressFileUpload["express-fileupload"]
        HTMLPDF["html-pdf"]
        PugTemplates["Pug Templates"]
        S3Optional["AWS S3 (Optional)"]
        LocalStorage["Local File System"]
    end
    
    Upload --> ExpressFileUpload
    ExpressFileUpload --> Storage
    Storage --> LocalStorage
    Storage -.-> S3Optional
    
    PDFGeneration --> HTMLPDF
    HTMLPDF --> PugTemplates
    PDFGeneration --> Storage
    
    Download --> LocalStorage
    Download -.-> S3Optional
```

The file handling system supports:

1. **File Uploads**: Using express-fileupload for handling multipart/form-data
2. **PDF Generation**: Using html-pdf with Pug templates for creating invoices, quotes, etc.
3. **Storage Options**: Files can be stored locally or in AWS S3 (if configured)
4. **Download Routes**: Dedicated endpoints for accessing and downloading generated files

Sources: [backend/package.json:18-24]()

### Email System

```mermaid
graph TD
    subgraph "Email Flow"
        Trigger["Email Trigger"]
        Template["Email Template"]
        Service["Email Service"]
        Delivery["Email Delivery"]
    end
    
    subgraph "Components"
        ResendAPI["Resend API"]
        PasswordReset["Password Reset"]
        Notification["Notifications"]
        InvoiceEmail["Invoice Emails"]
    end
    
    Trigger --> PasswordReset
    Trigger --> Notification
    Trigger --> InvoiceEmail
    
    PasswordReset --> Template
    Notification --> Template
    InvoiceEmail --> Template
    
    Template --> Service
    Service --> ResendAPI
    ResendAPI --> Delivery
```

The email system supports:

1. **Transactional Emails**: Password resets, account verification
2. **Notification Emails**: System alerts, task reminders
3. **Business Emails**: Invoice notifications, quote notifications
4. **Template System**: Email templates with dynamic content injection

Sources: [backend/package.json:35](), [backend/.env:3]()

## Deployment and Execution

The backend application can be run in several modes:

| Command | Purpose |
|---------|---------|
| npm start | Start the production server |
| npm run dev | Start the development server with hot reloading |
| npm run setup | Run the initial setup script to create admin user and settings |
| npm run reset | Reset the database to initial state |

Sources: [backend/package.json:8-15]()

## Environment Configuration

The backend supports different environments through the NODE_ENV variable:

1. **Development**: Enhanced logging, error details, and hot reloading
2. **Production**: Optimized performance, minimal logging, and error handling

Additional configuration can be set through the .env file to adjust database connections, external service credentials, and system behavior.

Sources: [backend/.env:1-8](), [backend/package.json:3-7]()

## Integration Points

The backend provides integration with several external services:

1. **MongoDB**: Primary data storage
2. **Email Service (Resend)**: For sending emails
3. **AWS S3 (Optional)**: For file storage
4. **OpenAI API (Optional)**: For AI-powered features

The system is designed with a modular architecture that allows for easy extension and integration with additional services as needed.

Sources: [backend/package.json:12-42](), [backend/.env:1-8]()

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/index.html](frontend/index.html)
- [frontend/src/apps/Header/UpgradeButton.jsx](frontend/src/apps/Header/UpgradeButton.jsx)
- [frontend/src/components/PageLoader/index.jsx](frontend/src/components/PageLoader/index.jsx)
- [frontend/src/forms/ForgetPasswordForm.jsx](frontend/src/forms/ForgetPasswordForm.jsx)
- [frontend/src/forms/LoginForm.jsx](frontend/src/forms/LoginForm.jsx)
- [frontend/src/forms/RegisterForm.jsx](frontend/src/forms/RegisterForm.jsx)
- [frontend/src/forms/ResetPasswordForm.jsx](frontend/src/forms/ResetPasswordForm.jsx)
- [frontend/src/layout/AuthLayout/index.jsx](frontend/src/layout/AuthLayout/index.jsx)
- [frontend/src/modules/AuthModule/SideContent.jsx](frontend/src/modules/AuthModule/SideContent.jsx)
- [frontend/src/modules/AuthModule/index.jsx](frontend/src/modules/AuthModule/index.jsx)
- [frontend/src/pages/ForgetPassword.jsx](frontend/src/pages/ForgetPassword.jsx)
- [frontend/src/pages/Login.jsx](frontend/src/pages/Login.jsx)
- [frontend/src/pages/ResetPassword.jsx](frontend/src/pages/ResetPassword.jsx)
- [frontend/src/style/images/idurar-crm-erp.svg](frontend/src/style/images/idurar-crm-erp.svg)
- [frontend/src/style/partials/auth.css](frontend/src/style/partials/auth.css)
- [frontend/src/style/partials/customAntd.css](frontend/src/style/partials/customAntd.css)
- [frontend/src/style/partials/navigation.css](frontend/src/style/partials/navigation.css)
- [frontend/vite.config.js](frontend/vite.config.js)

</details>



## Purpose and Scope

This document provides a detailed explanation of the JWT-based authentication system implemented in the IDURAR ERP/CRM application. It covers the login process, password reset flow, authentication components, and the interaction between frontend and backend for authentication purposes.

## Authentication Architecture Overview

The authentication system in IDURAR is built on JSON Web Tokens (JWT) and follows a standard authentication flow. The system provides login capabilities, password reset functionality, and secure routing between public and private sections of the application.

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        A["User Access"] --> B["Login Page"]
        B --> C{"Authentication\nSuccessful?"}
        C -->|Yes| D["Store JWT Token"]
        D --> E["Redirect to\nDashboard"]
        C -->|No| F["Display Error"]
        
        G["Password\nReset Request"] --> H["Email with\nReset Link"]
        H --> I["Reset Password\nPage"]
        I --> J["Update Password"]
        J --> B
    end
    
    subgraph "Component Architecture"
        B -.-> Login["LoginPage Component"]
        G -.-> ForgetPwd["ForgetPassword Component"]
        I -.-> ResetPwd["ResetPassword Component"]
        
        Login --> AuthModule["AuthModule"]
        ForgetPwd --> AuthModule
        ResetPwd --> AuthModule
        
        AuthModule --> AuthLayout["AuthLayout"]
        AuthLayout --> SideContent["SideContent"]
        AuthLayout --> Forms["Auth Forms"]
    end
```

Sources: [frontend/src/pages/Login.jsx](), [frontend/src/pages/ForgetPassword.jsx](), [frontend/src/pages/ResetPassword.jsx](), [frontend/src/modules/AuthModule/index.jsx]()

## Login System

The login system allows users to authenticate using their email and password. Upon successful authentication, the system stores the JWT token and redirects the user to the dashboard.

### Login Flow

```mermaid
sequenceDiagram
    actor "User" as User
    participant "LoginPage" as LoginPage
    participant "Redux" as Redux
    participant "Backend API" as API
    
    User->>LoginPage: Enter email/password
    LoginPage->>Redux: dispatch(login({loginData}))
    Redux->>API: POST /api/auth/login
    API-->>Redux: Return JWT token
    Redux-->>LoginPage: Update auth state (isSuccess)
    
    alt Authentication Successful
        LoginPage->>User: Redirect to Dashboard
    else Authentication Failed
        LoginPage->>User: Display error message
    end
```

The login component dispatches a Redux action that sends the credentials to the backend API. After successful authentication, the Redux store updates the authentication state, triggering a redirect to the dashboard.

Sources: [frontend/src/pages/Login.jsx:22-25](), [frontend/src/forms/LoginForm.jsx]()

### Login Component Structure

The login page uses a form component to collect user credentials and the AuthModule to provide a consistent authentication layout.

```mermaid
graph TD
    LoginPage["LoginPage\n(React Component)"] --> FormContainer["FormContainer\n(Form Container)"]
    FormContainer --> AntdForm["Antd Form"]
    AntdForm --> LoginForm["LoginForm\n(Credential Fields)"]
    LoginPage --> AuthModule["AuthModule\n(Layout Container)"]
    AuthModule --> AuthLayout["AuthLayout"]
    AuthLayout --> SideContent["SideContent\n(Logo & Branding)"]
```

The login form includes email and password fields with validation rules and a "Remember me" checkbox.

Sources: [frontend/src/pages/Login.jsx](), [frontend/src/forms/LoginForm.jsx](), [frontend/src/modules/AuthModule/index.jsx]()

## Password Recovery System

The password recovery system allows users to reset their password through a two-step process:

1. Request a password reset link via email
2. Set a new password using the link

### Password Reset Flow

```mermaid
sequenceDiagram
    actor "User" as User
    participant "ForgetPassword" as ForgetPwd
    participant "API" as API
    participant "Email Service" as Email
    participant "ResetPassword" as ResetPwd
    
    User->>ForgetPwd: Enter email address
    ForgetPwd->>API: POST /api/forgetpassword
    API->>Email: Generate reset token & send email
    Email-->>User: Email with reset link
    
    User->>ResetPwd: Click link with userId & resetToken
    ResetPwd->>API: POST /api/resetpassword
    API-->>ResetPwd: Confirm password reset
    ResetPwd->>User: Redirect to login page
```

The password reset flow begins with the user requesting a reset link by providing their email. After receiving the link via email, they can set a new password.

Sources: [frontend/src/pages/ForgetPassword.jsx](), [frontend/src/pages/ResetPassword.jsx](), [frontend/src/forms/ForgetPasswordForm.jsx](), [frontend/src/forms/ResetPasswordForm.jsx]()

## Authentication UI Components

The authentication system uses a consistent UI layout across all authentication pages, provided by the AuthModule and AuthLayout components.

### Component Hierarchy

```mermaid
graph TD
    subgraph "Auth Pages"
        Login["LoginPage"]
        Forget["ForgetPasswordPage"]
        Reset["ResetPasswordPage"]
    end
    
    subgraph "Shared Components"
        AuthModule["AuthModule"]
        AuthLayout["AuthLayout"]
        SideContent["SideContent"]
    end
    
    subgraph "Form Components"
        LoginForm["LoginForm"]
        ForgetPasswordForm["ForgetPasswordForm"]
        ResetPasswordForm["ResetPasswordForm"]
    end
    
    Login --> AuthModule
    Forget --> AuthModule
    Reset --> AuthModule
    
    AuthModule --> AuthLayout
    AuthLayout --> SideContent
    
    Login -.-> LoginForm
    Forget -.-> ForgetPasswordForm
    Reset -.-> ResetPasswordForm
```

The AuthModule component provides a consistent layout for all authentication pages, with a side content area for branding and a main content area for forms.

Sources: [frontend/src/modules/AuthModule/index.jsx](), [frontend/src/layout/AuthLayout/index.jsx](), [frontend/src/modules/AuthModule/SideContent.jsx]()

## Authentication Forms

The authentication system uses three main form components for different authentication functions:

### Login Form

The login form collects user credentials with validation:

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| Email | Input | Required, Email format | User's email address |
| Password | Password | Required | User's password |
| Remember me | Checkbox | Optional | Keep user logged in |

Sources: [frontend/src/forms/LoginForm.jsx]()

### Forget Password Form

The forget password form collects the user's email for password reset:

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| Email | Input | Required, Email format | User's email address |

Sources: [frontend/src/forms/ForgetPasswordForm.jsx]()

### Reset Password Form

The reset password form allows the user to set a new password:

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| Password | Password | Required | New password |
| Confirm Password | Password | Required, Match password | Confirm new password |

Sources: [frontend/src/forms/ResetPasswordForm.jsx]()

## Authentication Layout

The authentication pages use a responsive layout with a branding side panel and a form area:

```mermaid
graph LR
    AuthLayout["AuthLayout"] --> Row["Antd Row"]
    Row --> LeftCol["Left Column\n(Hidden on mobile)"]
    Row --> RightCol["Right Column\n(Form area)"]
    
    LeftCol --> SideContent["SideContent\n(Branding & information)"]
    RightCol --> Children["Auth Forms\n(Login/Reset/Forget)"]
```

The layout is responsive, hiding the side content on mobile devices and showing only the form area.

Sources: [frontend/src/layout/AuthLayout/index.jsx](), [frontend/src/modules/AuthModule/index.jsx]()

## Authentication Process Details

### Login Process

1. User navigates to `/login`
2. LoginPage component renders with LoginForm
3. User enters credentials and submits form
4. Form dispatches `login` Redux action
5. On successful authentication:
   - JWT token is stored
   - Redux state updates (`isSuccess` becomes true)
   - useEffect hook detects the successful login and redirects to dashboard

### Password Reset Process

1. User navigates to `/forgetpassword`
2. ForgetPassword component renders
3. User enters email and requests password reset
4. System sends an email with reset link
5. User clicks reset link (containing userId and resetToken)
6. ResetPassword component renders
7. User enters new password
8. System updates password and redirects to login

## Technical Implementation

The authentication system leverages several key technologies:

- **React** for UI components
- **Redux** for state management
- **Ant Design** for UI elements and forms
- **JWT** for stateless authentication

The auth module is designed to be modular, with separate components for different authentication functions, all sharing a common layout and styling.

Sources: [frontend/src/pages/Login.jsx](), [frontend/src/pages/ForgetPassword.jsx](), [frontend/src/pages/ResetPassword.jsx]()

---

# Page: Email System

# Email System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/src/app.js](backend/src/app.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/sendMail.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/sendMail.js)
- [backend/src/controllers/middlewaresControllers/createUserController/updatePassword.js](backend/src/controllers/middlewaresControllers/createUserController/updatePassword.js)
- [backend/src/controllers/middlewaresControllers/createUserController/updateProfile.js](backend/src/controllers/middlewaresControllers/createUserController/updateProfile.js)
- [backend/src/controllers/middlewaresControllers/createUserController/updateProfilePassword.js](backend/src/controllers/middlewaresControllers/createUserController/updateProfilePassword.js)
- [backend/src/emailTemplate/emailVerfication.js](backend/src/emailTemplate/emailVerfication.js)
- [backend/src/routes/appRoutes/appApi.js](backend/src/routes/appRoutes/appApi.js)
- [backend/src/routes/coreRoutes/coreApi.js](backend/src/routes/coreRoutes/coreApi.js)
- [frontend/src/forms/ResetPasswordForm.jsx](frontend/src/forms/ResetPasswordForm.jsx)
- [frontend/src/pages/ForgetPassword.jsx](frontend/src/pages/ForgetPassword.jsx)
- [frontend/src/pages/Login.jsx](frontend/src/pages/Login.jsx)
- [frontend/src/pages/ResetPassword.jsx](frontend/src/pages/ResetPassword.jsx)
- [frontend/src/style/images/idurar-crm-erp.svg](frontend/src/style/images/idurar-crm-erp.svg)

</details>



This document provides a comprehensive overview of the email system within the IDURAR ERP/CRM platform. The email system is responsible for all outbound email communications, including authentication-related emails (password reset) and business operation notifications (invoices, quotes, and payments).

For information about the overall authentication system, see [Authentication System](#3.1).

## 1. Email System Overview

The IDURAR email system provides functionality for sending transactional emails from the application to users. The system utilizes Resend API as its email delivery service and implements templated emails for consistent formatting and branding.

The primary use cases for the email system include:

1. Authentication-related communications (password reset)
2. Business document notifications (invoices, quotes, payment confirmations)

```mermaid
graph TD
    subgraph "Email System Components"
        ES["Email Service"] 
        ET["Email Templates"]
        EC["Email Controllers"]
    end
    
    subgraph "Authentication System"
        AR["Auth Routes"]
        AC["Auth Controllers"]
        PW["Password Reset Flow"]
    end
    
    subgraph "ERP Modules"
        IM["Invoice Module"]
        QM["Quote Module"]
        PM["Payment Module"]
    end
    
    AC --> ES
    PW --> ET
    IM --> EC
    QM --> EC
    PM --> EC
    EC --> ES
    ES --> ET
```

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/sendMail.js](), [backend/src/emailTemplate/emailVerfication.js](), [backend/src/routes/appRoutes/appApi.js]()

## 2. Email Service Configuration

The email service is implemented using the Resend API, a modern email delivery service. Configuration for the email service is managed through environment variables.

### Configuration Details

The email service requires the following configuration:
- `RESEND_API`: API key for authenticating with the Resend service
- `idurar_app_email`: The sender email address used for outgoing emails

```mermaid
sequenceDiagram
    participant App as "IDURAR Application"
    participant EmailService as "Email Service (sendMail.js)"
    participant ResendAPI as "Resend API"
    participant User as "End User"
    
    App->>EmailService: Call sendMail() with email details
    EmailService->>EmailService: Apply email template
    EmailService->>ResendAPI: Send email request
    ResendAPI->>User: Deliver email
    ResendAPI-->>EmailService: Return delivery status
    EmailService-->>App: Return result
```

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/sendMail.js]()

## 3. Email Templates

The system uses HTML email templates to create consistent, branded email communications. Currently, the main template implemented is for password verification/reset.

### Password Verification Template

The password verification template (`passwordVerfication`) provides a formatted email with:
- Customizable title (defaults to "Reset your Password")
- Personalized greeting with the recipient's name
- Password reset instructions
- Reset link for the user to click

The template is implemented as a JavaScript function that returns HTML content, making it easy to pass dynamic data such as the user's name and the reset link.

Sources: [backend/src/emailTemplate/emailVerfication.js]()

## 4. Authentication Email Workflows

### Password Reset Flow

The password reset functionality is a core email workflow in the system. It follows these steps:

1. User requests password reset by providing their email address
2. System generates a unique reset token and creates a reset link
3. Email is sent to the user with the reset link
4. User clicks the link and is directed to the password reset page
5. User enters and confirms a new password
6. System updates the user's password in the database

```mermaid
sequenceDiagram
    participant User
    participant ForgotPage as "Forget Password Page"
    participant Backend as "Backend API"
    participant EmailService as "Email Service"
    participant ResetPage as "Reset Password Page"
    participant DB as "Database"
    
    User->>ForgotPage: Enter email address
    ForgotPage->>Backend: POST /forgetpassword with email
    Backend->>DB: Generate reset token
    Backend->>EmailService: Call sendMail() with reset link
    EmailService->>User: Send password reset email
    User->>ResetPage: Click reset link with token
    ResetPage->>User: Display password reset form
    User->>ResetPage: Enter new password
    ResetPage->>Backend: POST /resetpassword with token and new password
    Backend->>DB: Verify token and update password
    Backend->>ResetPage: Return success response
    ResetPage->>User: Show success message
```

Sources: [frontend/src/pages/ForgetPassword.jsx](), [frontend/src/pages/ResetPassword.jsx](), [backend/src/controllers/middlewaresControllers/createAuthMiddleware/sendMail.js]()

### Frontend Implementation

The password reset functionality is implemented through two main frontend components:

1. **Forget Password Page**: Allows users to request a password reset by providing their email address. Upon successful submission, displays a confirmation message.

2. **Reset Password Page**: Accessed via the reset link, allows users to set a new password. Includes validation to ensure password confirmation matches.

Sources: [frontend/src/pages/ForgetPassword.jsx](), [frontend/src/pages/ResetPassword.jsx](), [frontend/src/forms/ResetPasswordForm.jsx]()

## 5. ERP Module Email Notifications

The system supports sending email notifications for various ERP modules including invoices, quotes, and payments. This functionality is implemented through specific email routes for each module.

### Mail Route Implementation

The application routes in `appApi.js` define a `/mail` endpoint for the invoice, quote, and payment entities. These routes enable sending email notifications related to these business documents.

```mermaid
graph TD
    subgraph "ERP Modules with Email Capability"
        IM["Invoice Module"]
        QM["Quote Module"]
        PM["Payment Module"]
    end
    
    subgraph "API Routes"
        IR["/invoice/mail"]
        QR["/quote/mail"]
        PR["/payment/mail"]
    end
    
    subgraph "Controllers"
        IC["Invoice Controller"]
        QC["Quote Controller"]
        PC["Payment Controller"]
    end
    
    subgraph "Email Services"
        ES["sendMail.js"]
        ET["Email Templates"]
    end
    
    IM --> IR
    QM --> QR
    PM --> PR
    
    IR --> IC
    QR --> QC
    PR --> PC
    
    IC --> ES
    QC --> ES
    PC --> ES
    
    ES --> ET
```

The mail functionality is conditionally added only to specific entity types:

```javascript
if (entity === 'invoice' || entity === 'quote' || entity === 'payment') {
  router.route(`/${entity}/mail`).post(catchErrors(controller['mail']));
}
```

This ensures that email capability is only available for business documents that commonly require notifications.

Sources: [backend/src/routes/appRoutes/appApi.js:19-21]()

## 6. Technical Implementation

### Email Sending Function

The core of the email system is the `sendMail` function, which:

1. Initializes the Resend API client with the API key
2. Formats the email with appropriate content using templates
3. Sends the email through the Resend service
4. Returns the result of the operation

```javascript
const sendMail = async ({
  email,           // Recipient email address
  name,            // Recipient name
  link,            // Link to include in the email (e.g., reset link)
  idurar_app_email, // Sender email address
  subject = 'Verify your email | idurar',
  type = 'emailVerfication',
  emailToken,
}) => {
  // Initialize Resend API client
  const resend = new Resend(process.env.RESEND_API);

  // Send email
  const { data } = await resend.emails.send({
    from: idurar_app_email,
    to: email,
    subject,
    html: passwordVerfication({ name, link }),
  });

  return data;
};
```

This function serves as the central mechanism for sending all transactional emails from the application.

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/sendMail.js]()

### Integration with User Password Management

The email system integrates with the authentication system to enable password reset functionality. When a user updates their password, the system manages password hashing and storage securely:

| Function | Purpose | Implementation Location |
|----------|---------|------------------------|
| `updatePassword` | Updates a user's password | [backend/src/controllers/middlewaresControllers/createUserController/updatePassword.js]() |
| `updateProfilePassword` | Updates a user's own password | [backend/src/controllers/middlewaresControllers/createUserController/updateProfilePassword.js]() |

These functions work in conjunction with the email system to complete the password reset workflow.

Sources: [backend/src/controllers/middlewaresControllers/createUserController/updatePassword.js](), [backend/src/controllers/middlewaresControllers/createUserController/updateProfilePassword.js]()

## 7. Future Enhancements

Potential enhancements to the email system could include:

1. Additional email templates for various business operations
2. Email customization options through the settings interface
3. Email scheduling and batch sending capabilities
4. Email tracking and analytics features
5. Support for additional email service providers

These enhancements would build upon the existing email system architecture to provide more comprehensive email capabilities.

---

# Page: ERP Core Modules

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

# Page: Dashboard Module

# Dashboard Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/layout/DashboardLayout/index.jsx](frontend/src/layout/DashboardLayout/index.jsx)
- [frontend/src/modules/DashboardModule/components/CustomerPreviewCard.jsx](frontend/src/modules/DashboardModule/components/CustomerPreviewCard.jsx)
- [frontend/src/modules/DashboardModule/components/PreviewCard.jsx](frontend/src/modules/DashboardModule/components/PreviewCard.jsx)
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx](frontend/src/modules/DashboardModule/components/RecentTable/index.jsx)
- [frontend/src/modules/DashboardModule/components/SummaryCard.jsx](frontend/src/modules/DashboardModule/components/SummaryCard.jsx)
- [frontend/src/modules/DashboardModule/index.jsx](frontend/src/modules/DashboardModule/index.jsx)
- [frontend/src/pages/Dashboard.jsx](frontend/src/pages/Dashboard.jsx)
- [frontend/src/redux/erp/reducer.js](frontend/src/redux/erp/reducer.js)
- [frontend/src/style/partials/header.css](frontend/src/style/partials/header.css)

</details>



The Dashboard Module provides a central overview of key business metrics and recent activities within the IDURAR ERP/CRM system. It serves as the main landing page after user login, offering at-a-glance insights into invoices, quotes, payments, and customer statistics.

## Purpose and Scope

This document describes the architecture, components, and functionality of the Dashboard Module, which displays summary cards, performance statistics, and recent activity tables. It focuses on how the dashboard fetches, processes, and visualizes system data to provide actionable insights to users.

## Dashboard Module Architecture

The Dashboard Module follows a component-based architecture with a main container component that orchestrates several specialized visualization components.

```mermaid
graph TD
    subgraph "Dashboard Module Structure"
        Dashboard["Dashboard Page"]
        DashboardModule["DashboardModule Component"]
        RowOne["First Row (Summary Cards)"]
        RowTwo["Second Row (Statistics & Customer)"]
        RowThree["Third Row (Recent Tables)"]
        
        Dashboard --> DashboardModule
        DashboardModule --> RowOne
        DashboardModule --> RowTwo
        DashboardModule --> RowThree
        
        RowOne --> |"4 cards"| SummaryCard["SummaryCard"]
        
        RowTwo --> |"Entity statistics"| PreviewCard["PreviewCard"]
        RowTwo --> CustomerPreviewCard["CustomerPreviewCard"]
        
        RowThree --> |"Recent invoices"| RecentTableInvoice["RecentTable (invoices)"]
        RowThree --> |"Recent quotes"| RecentTableQuote["RecentTable (quotes)"]
    end
```

Sources:
- [frontend/src/pages/Dashboard.jsx:1-4]()
- [frontend/src/modules/DashboardModule/index.jsx:1-199]()

## Component Breakdown

The Dashboard Module is composed of four main specialized components:

```mermaid
classDiagram
    class DashboardModule {
        -fetchInvoicesStats()
        -fetchQuotesStats()
        -fetchPaymentsStats()
        -getStatsData()
    }
    
    class SummaryCard {
        +title: string
        +prefix: string
        +data: number
        +isLoading: boolean
        +moneyFormatter()
    }
    
    class PreviewCard {
        +title: string
        +statistics: array
        +isLoading: boolean
        +entity: string
    }
    
    class CustomerPreviewCard {
        +isLoading: boolean
        +activeCustomer: number
        +newCustomer: number
    }
    
    class RecentTable {
        +entity: string
        +dataTableColumns: array
        -asyncList()
        -firstFiveItems()
        -handleRead()
        -handleEdit()
        -handleDownload()
    }
    
    DashboardModule --> "4" SummaryCard: displays summary metrics
    DashboardModule --> "2" PreviewCard: displays status statistics
    DashboardModule --> "1" CustomerPreviewCard: displays customer stats
    DashboardModule --> "2" RecentTable: displays recent records
```

Sources:
- [frontend/src/modules/DashboardModule/index.jsx:21-199]()
- [frontend/src/modules/DashboardModule/components/SummaryCard.jsx:1-98]()
- [frontend/src/modules/DashboardModule/components/PreviewCard.jsx:1-156]()
- [frontend/src/modules/DashboardModule/components/CustomerPreviewCard.jsx:1-63]()
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:1-106]()

### 1. SummaryCard Component

SummaryCard displays monetary metrics with a title, prefix, and formatted currency value.

**Key Features:**
- Displays loading state with Ant Design's Spin component
- Formats monetary values based on system currency settings
- Shows title and prefix for context (e.g., "Invoices" with "This month")
- Uses responsive layout for different screen sizes

Sources:
- [frontend/src/modules/DashboardModule/components/SummaryCard.jsx:1-98]()
- [frontend/src/modules/DashboardModule/index.jsx:130-154]()

### 2. PreviewCard Component

PreviewCard visualizes distribution of statuses for invoices and quotes using progress bars.

**Key Features:**
- Shows percentage distribution of different document statuses
- Has default templates for both invoice and quote statuses
- Displays loading state with Ant Design's Spin component
- Supports custom sorting of status bars

The component handles different status types:
- For invoices: draft, pending, overdue, paid, unpaid, partially
- For quotes: draft, pending, sent, accepted, declined, expired

Sources:
- [frontend/src/modules/DashboardModule/components/PreviewCard.jsx:1-156]()
- [frontend/src/modules/DashboardModule/index.jsx:106-125]()

### 3. CustomerPreviewCard Component

CustomerPreviewCard displays customer metrics with visual indicators.

**Key Features:**
- Shows new customers this month as a circular progress indicator
- Displays active customer percentage with directional arrows
- Uses Ant Design's Statistic and Progress components
- Shows loading state with Ant Design's Spin component

Sources:
- [frontend/src/modules/DashboardModule/components/CustomerPreviewCard.jsx:1-63]()
- [frontend/src/modules/DashboardModule/index.jsx:165-171]()

### 4. RecentTable Component

RecentTable displays the five most recent records for invoices and quotes.

**Key Features:**
- Fetches entity records from the API
- Limits display to the five most recent items
- Provides actions menu with options to view, edit, and download records
- Navigates to detailed views when actions are selected
- Formats monetary values according to document currency

Sources:
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:1-106]()
- [frontend/src/modules/DashboardModule/index.jsx:175-193]()

## Data Flow and API Integration

The Dashboard Module fetches data from multiple API endpoints and integrates it into the UI components.

```mermaid
sequenceDiagram
    participant DashboardModule as "DashboardModule"
    participant Redux as "Redux Store"
    participant API as "API Client Layer"
    participant Backend as "Backend Server"
    
    Note over DashboardModule: Component mounts
    
    DashboardModule->>Redux: Get default currency
    Redux-->>DashboardModule: Return currency settings
    
    DashboardModule->>API: fetchInvoicesStats(currency)
    DashboardModule->>API: fetchQuotesStats(currency)
    DashboardModule->>API: fetchPaymentsStats(currency)
    DashboardModule->>API: Get client summary
    
    API->>Backend: request.summary({entity: 'invoice', currency})
    Backend-->>API: Return invoice statistics
    API-->>DashboardModule: Update invoiceResult
    
    API->>Backend: request.summary({entity: 'quote', currency})
    Backend-->>API: Return quote statistics
    API-->>DashboardModule: Update quoteResult
    
    API->>Backend: request.summary({entity: 'payment', currency})
    Backend-->>API: Return payment statistics
    API-->>DashboardModule: Update paymentResult
    
    API->>Backend: request.summary({entity: 'client'})
    Backend-->>API: Return client statistics
    API-->>DashboardModule: Update clientResult
    
    Note over DashboardModule: In RecentTable components
    
    DashboardModule->>API: request.list({entity: 'invoice'})
    Backend-->>API: Return recent invoices
    API-->>DashboardModule: Display in RecentTable
    
    DashboardModule->>API: request.list({entity: 'quote'})
    Backend-->>API: Return recent quotes
    API-->>DashboardModule: Display in RecentTable
```

Sources:
- [frontend/src/modules/DashboardModule/index.jsx:26-59]()
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:87-94]()

### API Integration Hooks

The Dashboard Module uses two custom hooks for data fetching:

1. **useFetch**: For one-time data fetching, used for client data
2. **useOnFetch**: For controlled data fetching that depends on other factors, used for invoices, quotes, and payments

The module relies on the `request` utility which handles API communication, making the following calls:
- `request.summary({entity, options})`: For fetching summary statistics
- `request.list({entity})`: For fetching recent records

Sources:
- [frontend/src/modules/DashboardModule/index.jsx:33-49]()
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:87-94]()

## User Interaction and Navigation

The Dashboard Module provides several interactive elements for users to navigate to more detailed views.

### Record Actions

From the RecentTable component, users can:

1. **View details**: Navigate to a read-only detailed view of a record
2. **Edit record**: Navigate to an update form for modifying the record
3. **Download PDF**: Generate and download a PDF version of the record

When a user selects an action, the module:
1. Dispatches Redux actions to update the current item or action state
2. Uses React Router's `navigate` function to redirect to the appropriate page

Sources:
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:17-48]()
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:55-84]()

## Internationalization Support

The Dashboard Module fully supports multilingual display using the `useLanguage` hook provided by the Internationalization System (see [Internationalization System](#2.1)).

All user-facing text strings are passed through the `translate` function, ensuring the dashboard is displayed in the user's preferred language.

Sources:
- [frontend/src/modules/DashboardModule/index.jsx:14-22]()
- [frontend/src/modules/DashboardModule/components/PreviewCard.jsx:4-76]()
- [frontend/src/modules/DashboardModule/components/CustomerPreviewCard.jsx:4-22]()
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:9-19]()

## Currency and Money Formatting

The Dashboard Module handles currency display using the system's money format settings. It:

1. Retrieves default currency from Redux store
2. Uses `moneyFormatter` to format monetary values
3. Passes the correct currency code to API requests
4. Displays monetary values according to the user's locale preferences

Sources:
- [frontend/src/modules/DashboardModule/index.jsx:23-24]()
- [frontend/src/modules/DashboardModule/components/SummaryCard.jsx:2-8]()
- [frontend/src/modules/DashboardModule/index.jsx:83]()

## Layout and Responsive Design

The Dashboard Module uses Ant Design's `Row` and `Col` components to create a responsive grid layout. The layout changes based on screen size:

- First row: Four summary cards that adjust from 1 to 4 columns based on screen width
- Second row: Two entity statistic cards next to a customer preview card
- Third row: Two recent tables (invoices and quotes) that stack on smaller screens

Sources:
- [frontend/src/modules/DashboardModule/index.jsx:130-193]()
- [frontend/src/modules/DashboardModule/components/SummaryCard.jsx:10-16]()
- [frontend/src/modules/DashboardModule/components/PreviewCard.jsx:123-129]()

## Integration with Redux Store

The Dashboard Module interacts with the Redux store in several ways:

1. **Retrieving settings**: Gets money format and language settings
2. **Setting current item**: When a user selects an item to view or edit
3. **Setting current action**: When preparing to edit a record
4. **Navigating**: Using record IDs from the store to construct navigation URLs

Sources:
- [frontend/src/modules/DashboardModule/index.jsx:18-24]()
- [frontend/src/modules/DashboardModule/components/RecentTable/index.jsx:7-45]()
- [frontend/src/redux/erp/reducer.js:76-82]()
- [frontend/src/redux/erp/reducer.js:109-116]()

## Summary

The Dashboard Module serves as a comprehensive overview page for the IDURAR ERP/CRM system, giving users quick access to key metrics and recent activities. Through its component-based architecture, it effectively combines different data visualization components to present a coherent and valuable user experience.

The module demonstrates effective use of React patterns, API integration, state management, and responsive design principles to create a functional and informative dashboard.

---

# Page: Invoice Management

# Invoice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/SelectAsync/index.jsx](frontend/src/components/SelectAsync/index.jsx)
- [frontend/src/components/SelectTag/index.jsx](frontend/src/components/SelectTag/index.jsx)
- [frontend/src/forms/TaxForm.jsx](frontend/src/forms/TaxForm.jsx)
- [frontend/src/modules/ErpPanelModule/ReadItem.jsx](frontend/src/modules/ErpPanelModule/ReadItem.jsx)
- [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](frontend/src/modules/ErpPanelModule/UpdateItem.jsx)
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx](frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx)
- [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx](frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx)
- [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx](frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx)
- [frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx](frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx)
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx](frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx)
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx](frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx)
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx](frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx)
- [frontend/src/pages/Dashboard.jsx](frontend/src/pages/Dashboard.jsx)
- [frontend/src/pages/Invoice/index.jsx](frontend/src/pages/Invoice/index.jsx)
- [frontend/src/pages/Quote/index.jsx](frontend/src/pages/Quote/index.jsx)
- [frontend/src/pages/Taxes/index.jsx](frontend/src/pages/Taxes/index.jsx)
- [frontend/src/redux/erp/reducer.js](frontend/src/redux/erp/reducer.js)
- [frontend/src/request/errorHandler.js](frontend/src/request/errorHandler.js)
- [frontend/src/request/request.js](frontend/src/request/request.js)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the Invoice Management system within the IDURAR ERP/CRM platform. It covers the functionality for creating, reading, updating, and deleting invoices, as well as recording payments against invoices. For information about quote management, see [Quote Management](#4.3), and for payment processing details, see [Payment Processing](#4.4).

## Invoice Management Overview

The Invoice Management module is a core component of the ERP system, providing functionality for managing customer invoices throughout their lifecycle. The module leverages React for the frontend, with state management through Redux, and uses Ant Design (antd) components for the user interface.

```mermaid
flowchart TD
    subgraph "Invoice Lifecycle"
        A["Draft"] --> B["Pending"]
        B --> C["Sent"]
        C --> D1["Paid"]
        C --> D2["Partially Paid"]
        C --> D3["Overdue"]
    end

    subgraph "Invoice Module Components"
        E["InvoiceForm"] 
        F["InvoiceDataTable"]
        G["ReadItem"]
        H["UpdateItem"]
        I["RecordPayment"]
    end

    subgraph "API Endpoints"
        J["GET /invoice/list"]
        K["POST /invoice/create"]
        L["GET /invoice/read/:id"]
        M["PATCH /invoice/update/:id"]
        N["DELETE /invoice/delete/:id"]
        O["POST /invoice/mail"]
        P["GET /invoice/convert/:id"]
    end

    E --> K
    F --> J
    G --> L
    H --> M
    I --> M
```

Sources: [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:1-287](), [frontend/src/pages/Invoice/index.jsx:1-105](), [frontend/src/modules/ErpPanelModule/ReadItem.jsx:1-323](), [frontend/src/modules/ErpPanelModule/UpdateItem.jsx:1-176]()

## Invoice Data Structure

The invoice document includes metadata, client information, financial details, and line items. Here's the core structure of an invoice:

```mermaid
classDiagram
    class Invoice {
        +String _id
        +Number number
        +Number year
        +Date date
        +Date expiredDate
        +Client client
        +String status
        +String paymentStatus
        +Number subTotal
        +Number taxRate
        +Number taxTotal
        +Number total
        +Number credit
        +String currency
        +String notes
        +Item[] items
    }

    class Client {
        +String _id
        +String name
        +String email
        +String phone
        +String address
    }

    class Item {
        +String itemName
        +String description
        +Number quantity
        +Number price
        +Number total
    }

    Invoice "1" --> "1" Client: references
    Invoice "1" --> "*" Item: contains
```

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:81-96](), [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:66-212]()

## Creating Invoices

The invoice creation process involves a form with multiple sections for capturing client details, invoice metadata, line items, and financial calculations.

### Invoice Form Structure

The form is split into several sections:
1. Client and invoice metadata (number, year, status)
2. Date information (issue date, expiry date)
3. Line items (products/services)
4. Tax and total calculations

The form automatically generates an invoice number based on the last invoice number stored in the system settings.

```mermaid
sequenceDiagram
    actor User
    participant InvoiceForm
    participant Redux
    participant API
    participant Database
    
    User->>InvoiceForm: Fill form fields
    User->>InvoiceForm: Add line items
    InvoiceForm->>InvoiceForm: Calculate subtotal
    User->>InvoiceForm: Select tax rate
    InvoiceForm->>InvoiceForm: Calculate tax amount and total
    User->>InvoiceForm: Submit form
    InvoiceForm->>Redux: Dispatch create action
    Redux->>API: POST /invoice/create
    API->>Database: Store invoice
    Database-->>API: Return created invoice
    API-->>Redux: Return success response
    Redux-->>InvoiceForm: Update state
    InvoiceForm-->>User: Show success notification
```

Sources: [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:1-287](), [frontend/src/request/request.js:28-40]()

### Key Form Components

The invoice form utilizes several specialized components:

1. **Client Selection** - Uses `AutoCompleteAsync` to search and select clients, with an option to create a new client on the fly
2. **Item Rows** - Dynamic form list for adding multiple products/services with quantity and price
3. **Tax Selection** - Uses `SelectAsync` to choose a tax rate from predefined tax options
4. **Money Input** - Specialized component for currency input with proper formatting

Sources: [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:79-87](), [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:194-213](), [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:241-262]()

### Automatic Calculations

The form includes automatic calculations for:

1. Line item totals (`quantity * price`)
2. Invoice subtotal (sum of all line item totals)
3. Tax amount (`subtotal * taxRate`)
4. Invoice total (`subtotal + taxAmount`)

These calculations are performed in real-time as the user inputs data.

```javascript
// Calculation logic
useEffect(() => {
  const currentTotal = calculate.add(calculate.multiply(subTotal, taxRate), subTotal);
  setTaxTotal(Number.parseFloat(calculate.multiply(subTotal, taxRate)));
  setTotal(Number.parseFloat(currentTotal));
}, [subTotal, taxRate]);
```

Sources: [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:54-58](), [frontend/src/modules/ErpPanelModule/UpdateItem.jsx:65-81]()

## Managing Invoices

### Invoice Listing

The invoice list provides a comprehensive view of all invoices with filtering, searching, and sorting capabilities. Each row displays key invoice information and provides actions for viewing, editing, or deleting.

The data table displays the following columns:
- Invoice number
- Client name
- Issue date
- Expiry date
- Total amount
- Paid amount
- Status
- Payment status

Sources: [frontend/src/pages/Invoice/index.jsx:21-81]()

### Viewing Invoice Details

The invoice detail view provides a comprehensive display of all invoice information including:

1. Header with invoice number, status, and financial summary
2. Client information section
3. Itemized list of products/services
4. Financial summary (subtotal, tax, total)
5. Action buttons for operations like edit, download PDF, and send by email

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:126-321]()

### Updating Invoices

Updating an invoice follows a similar process to creation, with the form pre-populated with existing invoice data. The update process handles data transformations such as converting date strings to date objects for form display and back to strings for API submission.

```mermaid
sequenceDiagram
    participant User
    participant UpdateForm
    participant Redux
    participant API
    
    Redux->>UpdateForm: Load current invoice data
    UpdateForm->>UpdateForm: Transform dates to dayjs objects
    UpdateForm->>User: Display pre-populated form
    User->>UpdateForm: Modify fields
    UpdateForm->>UpdateForm: Calculate totals
    User->>UpdateForm: Submit form
    UpdateForm->>UpdateForm: Transform data for API
    UpdateForm->>Redux: Dispatch update action
    Redux->>API: PATCH /invoice/update/:id
    API-->>Redux: Return success response
    Redux-->>UpdateForm: Update state
    UpdateForm-->>User: Show success notification
```

Sources: [frontend/src/modules/ErpPanelModule/UpdateItem.jsx:83-104](), [frontend/src/modules/ErpPanelModule/UpdateItem.jsx:114-134](), [frontend/src/request/request.js:71-83]()

## Recording Payments

The system allows recording payments against invoices, which updates the payment status and the paid amount.

### Payment Recording Process

1. Navigate to an invoice
2. Click "Record Payment" button
3. Enter payment details (amount, date, method, reference)
4. Submit the payment

```mermaid
sequenceDiagram
    actor User
    participant RecordPaymentForm
    participant Redux
    participant API
    
    User->>RecordPaymentForm: Enter payment amount and details
    User->>RecordPaymentForm: Submit form
    RecordPaymentForm->>Redux: Dispatch recordPayment action
    Redux->>API: POST /invoice/recordPayment/:id
    API->>API: Update invoice credit and payment status
    API-->>Redux: Return updated invoice
    Redux-->>RecordPaymentForm: Update state
    RecordPaymentForm-->>User: Show success notification
```

Sources: [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx:1-143]()

## Additional Features

### PDF Generation and Download

Invoices can be downloaded as PDF documents for printing or sharing with clients. The PDF generation is handled by the backend when accessing the download URL.

```javascript
window.open(`${DOWNLOAD_BASE_URL}${entity}/${entity}-${currentErp._id}.pdf`, '_blank');
```

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:155-159]()

### Email Sending

Invoices can be sent directly to clients via email. The email functionality is handled through a custom hook that dispatches the mail action to the API.

```javascript
const { send, isLoading: mailInProgress } = useMail({ entity });

// ...

<Button
  loading={mailInProgress}
  onClick={() => {
    send(currentErp._id);
  }}
  icon={<MailOutlined />}
>
  {translate('Send by Email')}
</Button>
```

Sources: [frontend/src/modules/ErpPanelModule/ReadItem.jsx:164-173](), [frontend/src/request/request.js:274-286]()

## Error Handling and Notifications

The system includes comprehensive error handling for API communication, including:

1. Network connectivity checks
2. JWT token expiration handling
3. Server error handling
4. User notifications for success and failure

The error handling is centralized in the `errorHandler.js` file, which processes API responses and displays appropriate notifications to the user.

Sources: [frontend/src/request/errorHandler.js:1-104](), [frontend/src/request/request.js:37-38]()

## Integration with Other Modules

The Invoice Management module integrates with several other modules in the system:

1. **Client Module** - For selecting clients when creating invoices
2. **Tax Module** - For applying tax rates to invoices
3. **Payment Module** - For recording payments against invoices
4. **Quote Module** - For converting quotes to invoices
5. **Settings Module** - For configuring invoice numbering and other settings

```mermaid
flowchart TB
    A["Invoice Management"] --> B["Client Management"]
    A --> C["Tax Management"]
    A --> D["Payment Processing"]
    E["Quote Management"] --> A
    F["Settings Module"] --> A
    
    subgraph "Data Dependencies"
        B --> |"Client Data"| A
        C --> |"Tax Rates"| A
        F --> |"Invoice Numbers<br>Currency Settings"| A
    end
    
    subgraph "Process Flow"
        E --> |"Convert Quote"| A
        A --> |"Record Payment"| D
    end
```

Sources: [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:79-87](), [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:249-261](), [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:6-15](), [frontend/src/modules/ErpPanelModule/ReadItem.jsx:177-183]()

## Configuration and Settings

The Invoice Management module relies on several configuration settings:

### Finance Settings

Finance settings control the numbering sequence for invoices and other financial documents:

- `last_invoice_number` - The last used invoice number, used to generate the next number
- `last_quote_number` - The last used quote number
- `last_payment_number` - The last used payment number

Sources: [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:6-21]()

### General Settings

General settings affect the overall behavior of the system:

- `idurar_app_date_format` - The format used for displaying dates throughout the application
- `idurar_app_company_email` - The company email used for sending invoices

Sources: [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx:13-86]()

## Technical Implementation Details

### Component Hierarchy

The Invoice Management module follows a nested component structure:

```
InvoiceDataTableModule
├── ErpPanel
│   ├── DataTable
│   ├── CreateItem
│   │   └── InvoiceForm
│   ├── ReadItem
│   └── UpdateItem
│       └── InvoiceForm
└── RecordPaymentModule
    └── Payment
        └── RecordPayment
```

Sources: [frontend/src/pages/Invoice/index.jsx:104](), [frontend/src/modules/ErpPanelModule/UpdateItem.jsx:171-172](), [frontend/src/modules/ErpPanelModule/ReadItem.jsx:70-323]()

### State Management

The module uses Redux for state management with the following key state slices:

1. `erp.list` - Stores the list of invoices
2. `erp.current` - Stores the currently selected invoice
3. `erp.create` - Handles invoice creation state
4. `erp.update` - Handles invoice update state
5. `erp.delete` - Handles invoice deletion state
6. `erp.recordPayment` - Handles payment recording state

Sources: [frontend/src/redux/erp/reducer.js:3-68]()

### API Communication

API requests are handled through a centralized request module that provides standardized methods for CRUD operations:

```javascript
// Creating an invoice
request.create({ entity: 'invoice', jsonData: formData });

// Reading an invoice
request.read({ entity: 'invoice', id: invoiceId });

// Updating an invoice
request.update({ entity: 'invoice', id: invoiceId, jsonData: formData });

// Deleting an invoice
request.delete({ entity: 'invoice', id: invoiceId });

// Listing invoices
request.list({ entity: 'invoice', options: { page, pageSize } });

// Sending an invoice by email
request.mail({ entity: 'invoice', jsonData: { id: invoiceId } });
```

Sources: [frontend/src/request/request.js:28-40](), [frontend/src/request/request.js:58-70](), [frontend/src/request/request.js:71-83](), [frontend/src/request/request.js:102-114](), [frontend/src/request/request.js:155-174](), [frontend/src/request/request.js:274-286]()

## Conclusion

The Invoice Management module provides a comprehensive solution for creating, tracking, and managing invoices in the IDURAR ERP/CRM system. It integrates with other modules to provide a seamless experience for managing the entire financial lifecycle from quotation to payment receipt. The module is highly configurable through system settings and supports key features like PDF generation and email communication with clients.

---

# Page: Quote Management

# Quote Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [frontend/src/forms/TaxForm.jsx](frontend/src/forms/TaxForm.jsx)
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx](frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx)
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx](frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx)
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx](frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx)
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx](frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx)
- [frontend/src/pages/Invoice/InvoiceCreate.jsx](frontend/src/pages/Invoice/InvoiceCreate.jsx)
- [frontend/src/pages/Invoice/InvoiceRead.jsx](frontend/src/pages/Invoice/InvoiceRead.jsx)
- [frontend/src/pages/Invoice/InvoiceUpdate.jsx](frontend/src/pages/Invoice/InvoiceUpdate.jsx)
- [frontend/src/pages/Taxes/index.jsx](frontend/src/pages/Taxes/index.jsx)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the Quote Management system in the IDURAR ERP/CRM platform. It covers the structure, functionality, and workflows of the quote creation and management process. For information about converting quotes to invoices or handling payments, see [Invoice Management](#4.2) and [Payment Processing](#4.4).

## Quote Management Overview

The Quote Management module enables users to create, edit, and track client quotations (also known as proposals or estimates). Quotes serve as formal offers to clients, detailing products or services with pricing before converting them to invoices.

### Key Features

- Create and manage quotes with customizable line items
- Associate quotes with specific clients
- Set quote expiration dates
- Track quote status (draft, pending, sent, accepted, declined)
- Apply tax rates
- Automatic calculation of subtotals and totals

```mermaid
flowchart TB
    subgraph "Quote Management System"
        Create["Create Quote"] --> Draft["Draft Status"]
        Draft --> Send["Send to Client"]
        Send --> Pending["Pending Status"]
        Pending --> ClientReview["Client Review"]
        ClientReview --> Decision{"Client Decision"}
        Decision -->|Accept| Accepted["Accepted Status"]
        Decision -->|Decline| Declined["Declined Status"]
        Accepted --> Convert["Convert to Invoice"]
    end
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:129-136]()

## Quote Data Model

Quotes consist of various attributes that define their structure and relationship to clients and finance settings.

### Core Quote Attributes

| Attribute     | Description                                           | Type             |
|---------------|-------------------------------------------------------|------------------|
| client        | Reference to the client receiving the quote           | Reference Object |
| number        | Sequential quote identifier                           | Number           |
| year          | Year of quote generation                              | Number           |
| status        | Current state (draft, pending, sent, accepted, etc.)  | String           |
| date          | Creation date                                         | Date             |
| expiredDate   | Date when the quote offer expires                     | Date             |
| notes         | Additional information or terms                       | String           |
| items         | Line items with descriptions, quantities, and prices  | Array            |
| taxRate       | Applied tax percentage                                | Number           |
| subTotal      | Sum of all items before tax                           | Number           |
| total         | Final amount including tax                            | Number           |

```mermaid
classDiagram
    class Quote {
        +ObjectId _id
        +Object client
        +Number number
        +Number year
        +String status
        +Date date
        +Date expiredDate
        +String notes
        +Array items
        +Number taxRate
        +Number subTotal
        +Number total
    }
    
    class Item {
        +String itemName
        +String description
        +Number quantity
        +Number price
        +Number total
    }
    
    class Client {
        +ObjectId _id
        +String name
        +String email
        +String phone
    }
    
    Quote "1" --> "1" Client: belongs to
    Quote "1" --> "many" Item: contains
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:66-287]()

## Quote Form Implementation

The quote form is implemented as a React component that allows users to input all required information and dynamically calculate totals as items are added or modified.

### Form Structure

```mermaid
flowchart TD
    subgraph "QuoteForm Component"
        MainForm["QuoteForm"]
        LoadForm["LoadQuoteForm"]
        ClientSection["Client Selection"]
        QuoteDetails["Quote Details\n(Number, Year, Status)"]
        DateSection["Dates\n(Creation, Expiry)"]
        ItemsSection["Line Items"]
        CalculationSection["Financial Calculations"]
        TaxSection["Tax Application"]
    end
    
    MainForm --> LoadForm
    LoadForm --> ClientSection
    LoadForm --> QuoteDetails
    LoadForm --> DateSection
    LoadForm --> ItemsSection
    ItemsSection --> CalculationSection
    CalculationSection --> TaxSection
    
    subgraph "External Components"
        AutoComplete["AutoCompleteAsync"]
        ItemRow["ItemRow"]
        SelectAsync["SelectAsync"]
        MoneyInput["MoneyInputFormItem"]
    end
    
    ClientSection --> AutoComplete
    ItemsSection --> ItemRow
    TaxSection --> SelectAsync
    CalculationSection --> MoneyInput
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:22-30](), [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:32-287]()

### Key Form Components

1. **Client Selection**: Uses `AutoCompleteAsync` to search and select from existing clients or add new ones
2. **Quote Details**: Fields for quote number, year, and status
3. **Date Fields**: Creation date and expiry date using DatePicker
4. **Item List**: Dynamic list of line items with description, quantity, and price
5. **Calculations**: Automatic computation of subtotal, tax amount, and total

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:69-175](), [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:195-213]()

## Quote Status Workflow

Quotes in the system follow a defined lifecycle that tracks their progress from creation to client decision.

### Status Types

| Status    | Description                                                |
|-----------|------------------------------------------------------------|
| draft     | Initial status when quote is being created or edited       |
| pending   | Quote is finalized but awaiting internal approval          |
| sent      | Quote has been delivered to the client                     |
| accepted  | Client has approved the quote                              |
| declined  | Client has rejected the quote                              |

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Pending: Finalize
    Pending --> Sent: Send to client
    Sent --> Accepted: Client approves
    Sent --> Declined: Client rejects
    Accepted --> [*]: Process complete
    Declined --> [*]: Process complete
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:129-136]()

## Quote Calculation System

Quotes include a calculation system that automatically computes financial totals based on line items and tax rates.

### Calculation Process

1. Each line item calculates its own total (quantity × price)
2. All line item totals are summed to create the subtotal
3. Tax is calculated based on the selected tax rate (subtotal × tax rate)
4. Final total is computed (subtotal + tax amount)

```mermaid
flowchart LR
    subgraph "Item 1"
        quantity1["Quantity"] --"×"--> price1["Price"]
        price1 --> itemTotal1["Item Total"]
    end
    
    subgraph "Item 2"
        quantity2["Quantity"] --"×"--> price2["Price"]
        price2 --> itemTotal2["Item Total"]
    end
    
    subgraph "Item N"
        quantityN["Quantity"] --"×"--> priceN["Price"]
        priceN --> itemTotalN["Item Total"]
    end
    
    itemTotal1 --"+"--> subTotal["Subtotal"]
    itemTotal2 --"+"--> subTotal
    itemTotalN --"+"--> subTotal
    
    subgraph "Tax Calculation"
        subTotal --"×"--> taxRate["Tax Rate"]
        taxRate --> taxAmount["Tax Amount"]
    end
    
    subTotal --"+"--> grandTotal["Grand Total"]
    taxAmount --"+"--> grandTotal
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:41-58](), [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:215-285]()

## Integration with Tax System

The quote system integrates with the tax management module to apply appropriate tax rates to quotes.

### Tax Selection and Application

Quotes retrieve available tax rates from the system and allow users to select the appropriate rate for each quote. The system supports:

1. Selection from predefined tax rates
2. Direct navigation to tax management to create new rates
3. Automatic calculation of tax amount based on the selected rate

```mermaid
flowchart TD
    QuoteForm["QuoteForm"] --> SelectAsync["SelectAsync Component"]
    SelectAsync --> TaxSelection["Tax Selection"]
    TaxSelection --> ExistingTax["Use Existing Tax"]
    TaxSelection --> CreateNewTax["Create New Tax"]
    
    ExistingTax --> ApplyTax["Apply Tax to Quote"]
    CreateNewTax --> RedirectToTax["Redirect to Tax Management"]
    RedirectToTax --> NewTaxCreation["Create New Tax"]
    NewTaxCreation --> ReturnToQuote["Return to Quote"]
    ReturnToQuote --> ApplyTax
    
    ApplyTax --> CalculateTaxAmount["Calculate Tax Amount"]
    CalculateTaxAmount --> UpdateTotal["Update Quote Total"]
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:241-263](), [frontend/src/pages/Taxes/index.jsx:10-123]()

## Quote Numbering System

The system maintains sequential quote numbers through the Finance Settings module. Each new quote automatically gets assigned the next available number in sequence.

### Numbering Process

1. The system retrieves the last used quote number from finance settings
2. A new quote is assigned the next number in sequence (last_quote_number + 1)
3. When a quote is saved, the finance settings are updated

```mermaid
flowchart LR
    subgraph "Finance Settings"
        LastQuoteNumber["last_quote_number"]
    end
    
    subgraph "Quote Creation"
        NewQuote["New Quote"]
        AssignNumber["Assign Number"]
    end
    
    LastQuoteNumber --"Retrieve"--> AssignNumber
    AssignNumber --"last_quote_number + 1"--> NewQuote
    NewQuote --"Update after save"--> LastQuoteNumber
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:23-36](), [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:11-15]()

## Comparison with Invoice Module

The Quote module shares many similarities with the Invoice module but has some key differences in its implementation and workflow.

### Similarities and Differences

| Feature | Quote Module | Invoice Module |
|---------|-------------|----------------|
| Basic Structure | Client, items, tax, totals | Client, items, tax, totals |
| Status Options | draft, pending, sent, accepted, declined | draft, pending, sent |
| Conversion | Can be converted to invoice | Created directly or from quote |
| Form Fields | Nearly identical structure | Nearly identical structure |
| Purpose | Pre-sale proposal | Formal billing document |

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:129-136](), [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:129-135]()

## Technical Implementation Details

### Form State Management

The Quote Form uses React hooks for state management:

1. `useState` for tracking form state variables:
   - Current tax rate
   - Total and subtotal amounts
   - Quote number

2. `useEffect` for reactive calculations:
   - Recalculating totals when items or tax rate changes
   - Setting initial field values when editing existing quotes

3. `useRef` for DOM manipulation:
   - Auto-adding the first item row when the form loads

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:36-64]()

### Dynamic Item Management

The form allows for dynamic management of line items using Ant Design's Form.List component:

```mermaid
flowchart TD
    FormList["Form.List Component"] --> RenderItems["Render Existing Items"]
    FormList --> AddItem["Add New Item Button"]
    FormList --> RemoveItem["Remove Item Functionality"]
    
    RenderItems --> ItemRow["ItemRow Component"]
    ItemRow --> ItemName["Item Name Field"]
    ItemRow --> Description["Description Field"]
    ItemRow --> Quantity["Quantity Field"]
    ItemRow --> Price["Price Field"]
    ItemRow --> Total["Calculated Total"]
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:195-213]()

### Internationalization

The Quote module uses the system's internationalization capabilities to support multiple languages:

1. All UI text is wrapped in a `translate` function from `useLanguage` hook
2. Date formats are localized using the `useDate` hook

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:33-34]()

---

# Page: Payment Processing

# Payment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/src/controllers/appControllers/invoiceController/create.js](backend/src/controllers/appControllers/invoiceController/create.js)
- [backend/src/controllers/appControllers/paymentController/create.js](backend/src/controllers/appControllers/paymentController/create.js)
- [backend/src/controllers/appControllers/quoteController/create.js](backend/src/controllers/appControllers/quoteController/create.js)
- [frontend/src/components/SelectAsync/index.jsx](frontend/src/components/SelectAsync/index.jsx)
- [frontend/src/components/SelectTag/index.jsx](frontend/src/components/SelectTag/index.jsx)
- [frontend/src/locale/translation/en_us.js](frontend/src/locale/translation/en_us.js)
- [frontend/src/modules/ErpPanelModule/ReadItem.jsx](frontend/src/modules/ErpPanelModule/ReadItem.jsx)
- [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](frontend/src/modules/ErpPanelModule/UpdateItem.jsx)
- [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx](frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx)
- [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx](frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx)
- [frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx](frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx)
- [frontend/src/pages/Invoice/index.jsx](frontend/src/pages/Invoice/index.jsx)
- [frontend/src/pages/Payment/index.jsx](frontend/src/pages/Payment/index.jsx)
- [frontend/src/pages/Quote/index.jsx](frontend/src/pages/Quote/index.jsx)
- [frontend/src/request/errorHandler.js](frontend/src/request/errorHandler.js)
- [frontend/src/request/request.js](frontend/src/request/request.js)

</details>



## Purpose and Scope

This document details the payment processing system within the IDURAR ERP/CRM platform. It explains how payments are recorded, managed, and linked to invoices, including the data flow, user interfaces, and technical implementation. For information about invoice management, see [Invoice Management](#4.2).

## Overview

The payment processing system enables users to record and track payments made against invoices. It supports partial and full payments, automatically updates invoice payment statuses, and maintains a comprehensive record of all financial transactions.

```mermaid
flowchart TD
    subgraph "Payment Processing Flow"
        A["Client Makes Payment"] --> B["Record Payment in System"]
        B --> C["System Links Payment to Invoice"]
        C --> D["Invoice Payment Status Updated"]
        D --> E["Payment Records Maintained"]
    end
```

Sources: [backend/src/controllers/appControllers/paymentController/create.js:9-84](), [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx:1-142]()

## Payment Data Model

Payments in IDURAR are entities that track financial transactions made against invoices. The system maintains relationships between payments, invoices, clients, and payment modes.

```mermaid
erDiagram
    PAYMENT {
        string _id
        string invoice
        number amount
        date date
        number number
        number year
        string paymentMode
        string pdf
        string reference
        string createdBy
    }
    
    INVOICE {
        string _id
        string client
        array items
        number subTotal
        number taxTotal
        number total
        number credit
        string paymentStatus
        array payment
    }
    
    CLIENT {
        string _id
        string name
        string email
        string phone
        string address
    }
    
    PAYMENT }o--|| INVOICE : "applies_to"
    INVOICE }o--|| CLIENT : "belongs_to"
    PAYMENT }o--|| PAYMENT_MODE : "uses"
```

Sources: [backend/src/controllers/appControllers/paymentController/create.js:3-4](), [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx:38-53]()

## Recording Payments

### Payment Recording Process

When recording a payment against an invoice, the system performs the following operations:

1. Validates the payment amount (cannot be zero or exceed the remaining balance)
2. Creates the payment record linked to the invoice
3. Updates the invoice's payment status and credit amount
4. Generates a PDF receipt for the payment

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (RecordPaymentModule)"
    participant API as "Payment API"
    participant Backend as "Payment Controller"
    participant DB as "MongoDB"

    User->>Frontend: Enter payment details
    Frontend->>API: Submit payment data
    API->>Backend: Create payment request
    Backend->>DB: Get invoice details
    DB-->>Backend: Return invoice data
    Backend->>Backend: Validate payment amount
    Note over Backend: Check amount > 0 and <= remaining balance
    Backend->>DB: Create payment record
    Backend->>DB: Update invoice (credit & payment status)
    DB-->>Backend: Return updated data
    Backend-->>API: Return success response
    API-->>Frontend: Display confirmation
    Frontend-->>User: Show payment recorded
```

Sources: [backend/src/controllers/appControllers/paymentController/create.js:11-83](), [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx:16-142]()

### Payment Amount Validation

The system ensures that payment amounts are valid by:

- Preventing zero-amount payments
- Calculating the maximum allowable payment (invoice total minus existing payments)
- Rejecting payments that exceed the maximum amount

```javascript
// Backend validation logic for payment amounts
const maxAmount = calculate.sub(calculate.sub(previousTotal, previousDiscount), previousCredit);

if (req.body.amount > maxAmount) {
  return res.status(202).json({
    success: false,
    result: null,
    message: `The Max Amount you can add is ${maxAmount}`,
  });
}
```

Sources: [backend/src/controllers/appControllers/paymentController/create.js:11-38]()

## Payment Status Management

Invoices have three possible payment statuses that are automatically updated when payments are recorded:

| Status | Description | Condition |
|--------|-------------|-----------|
| unpaid | No payments made | credit = 0 |
| partially | Some payments made | 0 < credit < total |
| paid | Fully paid | credit = total |

The payment status calculation is performed in the backend:

```mermaid
stateDiagram-v2
    [*] --> "unpaid"
    "unpaid" --> "partially": Partial payment recorded
    "partially" --> "partially": Additional partial payment
    "partially" --> "paid": Full amount reached
    "unpaid" --> "paid": Full payment at once
    "paid" --> [*]
```

Sources: [backend/src/controllers/appControllers/paymentController/create.js:59-64](), [frontend/src/pages/Invoice/index.jsx:79-81]()

## User Interface Components

### Payment List View

The payment list displays all recorded payments with details including:

- Payment number
- Client name
- Amount paid
- Date of payment
- Related invoice number
- Payment mode

The data table configuration:

```javascript
const dataTableColumns = [
  { title: translate('Number'), dataIndex: 'number' },
  { title: translate('Client'), dataIndex: ['client', 'name'] },
  { title: translate('Amount'), dataIndex: 'amount' },
  { title: translate('Date'), dataIndex: 'date' },
  { title: translate('Number'), dataIndex: ['invoice', 'number'] },
  { title: translate('year'), dataIndex: ['invoice', 'year'] },
  { title: translate('Payment Mode'), dataIndex: ['paymentMode', 'name'] },
];
```

Sources: [frontend/src/pages/Payment/index.jsx:19-62]()

### Payment Detail View

The payment detail view shows comprehensive information about a specific payment:

- Payment number and year
- Client details
- Payment amount
- Invoice information
- Payment status
- Financial totals (invoice total, amount paid, remaining balance)

Sources: [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx:73-232]()

### Record Payment Form

The record payment form allows users to:

- Select an invoice
- Enter payment amount
- Choose payment mode
- Add reference information
- Submit the payment for processing

Sources: [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx:44-138]()

## API Communication

The frontend communicates with the backend using HTTP requests through the request module:

```mermaid
flowchart LR
    subgraph "Frontend"
        A["React Components"] --> B["Redux Actions"]
        B --> C["API Client Layer"]
    end
    
    subgraph "Backend"
        D["Express Routes"] --> E["Payment Controller"]
        E --> F["MongoDB Models"]
    end
    
    C --"HTTP Requests"--> D
```

Key API endpoints for payment processing:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/payment/create` | POST | Create a new payment |
| `/payment/read/:id` | GET | Get payment details |
| `/payment/update/:id` | PATCH | Update a payment |
| `/payment/list` | GET | List all payments |

Sources: [frontend/src/request/request.js:28-42](), [frontend/src/request/request.js:58-70]()

## Error Handling

The payment processing system includes robust error handling:

- Validation errors for payment amounts
- Network connectivity checks
- Authentication verification
- User-friendly error messages

The frontend uses the `errorHandler` module to process and display appropriate error messages:

```javascript
// Error handling for API responses
if (response && response.status) {
  const message = response.data && response.data.message;
  const errorText = message || codeMessage[response.status];
  notification.error({
    message: `Request error ${status}`,
    description: errorText,
  });
}
```

Sources: [frontend/src/request/errorHandler.js:4-101]()

## Integration with Invoice System

The payment system is tightly integrated with the invoice system:

1. Payments reference an invoice by ID
2. Invoice credit amounts are automatically updated when payments are recorded
3. Invoice payment status is recalculated after each payment
4. The UI allows viewing invoices from payment records and vice versa

This integration ensures financial data consistency across the system.

Sources: [backend/src/controllers/appControllers/paymentController/create.js:66-77](), [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx:178-180]()

## PDF Generation and Emails

For each payment, the system:

1. Generates a PDF receipt with payment details
2. Allows sending the receipt to clients via email
3. Enables downloading the PDF for record-keeping

```javascript
// PDF generation and download
<Button
  onClick={() => {
    window.open(
      `${DOWNLOAD_BASE_URL}${entity}/${entity}-${currentErp._id}.pdf`,
      '_blank'
    );
  }}
  icon={<FilePdfOutlined />}
>
  {translate('Download PDF')}
</Button>
```

Sources: [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx:92-101](), [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx:104-113]()

## Internationalization

The payment processing UI supports multiple languages through the internationalization system:

- All labels and messages are translated using the `translate` function
- Date and currency formats adapt to locale settings
- Error messages are displayed in the user's chosen language

Sources: [frontend/src/locale/translation/en_us.js:385-397](), [frontend/src/pages/Payment/index.jsx:8-10]()

## Technical Implementation

### Frontend Components

The payment module's frontend is composed of several React components:

- `PaymentDataTableModule`: Displays the list of payments
- `ReadItem`: Shows detailed payment information
- `Payment`: Container for payment forms
- `RecordPayment`: Form for recording new payments
- `UpdatePayment`: Form for updating existing payments

Sources: [frontend/src/pages/Payment/index.jsx:7](), [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx:27](), [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx:11]()

### Backend Controllers

The backend payment processing is handled by controllers:

- `create.js`: Creates new payment records
- `read.js`: Retrieves payment information
- `update.js`: Updates existing payments
- `list.js`: Lists payments based on criteria

Sources: [backend/src/controllers/appControllers/paymentController/create.js:9]()

### Data Flow

The data flow for payment processing follows this pattern:

1. User initiates payment recording from an invoice
2. Frontend collects payment details through forms
3. API request sent to backend with payment data
4. Backend validates and processes the payment
5. Database updated with new payment and invoice status
6. Response sent back to frontend
7. UI updated to reflect the new payment

This process ensures data integrity and provides immediate feedback to users.

Sources: [frontend/src/request/request.js:28-42](), [backend/src/controllers/appControllers/paymentController/create.js:11-83]()

## Conclusion

The payment processing system in IDURAR ERP/CRM provides a comprehensive solution for tracking financial transactions related to invoices. Its integration with other modules ensures consistent data across the platform while offering a user-friendly interface for recording and managing payments.

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/CollapseBox/index.jsx](frontend/src/components/CollapseBox/index.jsx)
- [frontend/src/components/TabsContent/TabsContent.jsx](frontend/src/components/TabsContent/TabsContent.jsx)
- [frontend/src/context/appContext/reducer.jsx](frontend/src/context/appContext/reducer.jsx)
- [frontend/src/forms/TaxForm.jsx](frontend/src/forms/TaxForm.jsx)
- [frontend/src/layout/SettingsLayout/index.jsx](frontend/src/layout/SettingsLayout/index.jsx)
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx](frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx)
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx](frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx)
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx](frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx)
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx](frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx)
- [frontend/src/pages/Settings/GeneralSettings.jsx](frontend/src/pages/Settings/GeneralSettings.jsx)
- [frontend/src/pages/Settings/MoneyFormatSettings.jsx](frontend/src/pages/Settings/MoneyFormatSettings.jsx)
- [frontend/src/pages/Settings/Settings.jsx](frontend/src/pages/Settings/Settings.jsx)
- [frontend/src/pages/Taxes/index.jsx](frontend/src/pages/Taxes/index.jsx)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the Settings and Configuration system in the IDURAR ERP/CRM platform. It covers the various configuration options available to users and administrators, how these settings are structured within the codebase, and how they affect other parts of the application. The settings module allows users to customize the behavior, appearance, and business logic of the ERP/CRM system to match their specific requirements.

For information about state management patterns used throughout the application, see [State Management](#2.3).

Sources: [frontend/src/pages/Settings/Settings.jsx:1-59]()

## Settings Module Architecture

The Settings module in IDURAR is organized into a tabbed interface with multiple categories of settings. Each category focuses on specific aspects of system configuration.

### Settings Module Structure

```mermaid
graph TD
    subgraph "Settings Entry Point"
        SettingsPage["Settings.jsx"]
    end

    subgraph "Settings Categories"
        GeneralSettings["GeneralSettings"]
        CompanySettings["CompanySettings"]
        CompanyLogo["CompanyLogoSettings"]
        MoneyFormat["MoneyFormatSettings"]
        FinanceSettings["FinanceSettings"]
    end

    subgraph "UI Components"
        TabsContent["TabsContent"]
        SettingsLayout["SettingsLayout"]
    end

    subgraph "Settings Forms"
        GeneralSettingForm["GeneralSettingForm"]
        FinanceSettingsForm["FinanceSettingsForm"]
        MoneyFormatForm["MoneyFormatForm"]
        CompanySettingsForm["CompanySettingsForm"]
    end

    subgraph "Related Modules"
        TaxModule["Tax Module"]
    end

    SettingsPage --> TabsContent
    TabsContent --> GeneralSettings
    TabsContent --> CompanySettings
    TabsContent --> CompanyLogo
    TabsContent --> MoneyFormat
    TabsContent --> FinanceSettings
    
    GeneralSettings --> GeneralSettingForm
    FinanceSettings --> FinanceSettingsForm
    MoneyFormat --> MoneyFormatForm
    CompanySettings --> CompanySettingsForm
    
    FinanceSettings --> TaxModule
```

Sources: 
- [frontend/src/pages/Settings/Settings.jsx:20-59]()
- [frontend/src/components/TabsContent/TabsContent.jsx:1-82]()
- [frontend/src/layout/SettingsLayout/index.jsx:1-77]()

### Settings Data Flow

```mermaid
graph TD
    subgraph "User Interface"
        SettingsForms["Settings Forms"]
    end

    subgraph "State Management"
        ReduxStore["Redux Store"]
        SettingsSelectors["Settings Selectors"]
    end

    subgraph "API Layer"
        RESTEndpoints["REST Endpoints"]
    end

    subgraph "Database"
        SettingsCollection["Settings Collection"]
    end

    subgraph "Application Modules"
        InvoiceModule["Invoice Module"]
        QuoteModule["Quote Module"]
        PaymentModule["Payment Module"]
        UIComponents["UI Components"]
    end

    SettingsForms -->|"Update Settings"| ReduxStore
    ReduxStore -->|"Persist Settings"| RESTEndpoints
    RESTEndpoints -->|"Store Settings"| SettingsCollection
    SettingsCollection -->|"Load Settings"| RESTEndpoints
    RESTEndpoints -->|"Initialize State"| ReduxStore
    ReduxStore -->|"Provide Settings"| SettingsSelectors
    SettingsSelectors -->|"selectFinanceSettings"| InvoiceModule
    SettingsSelectors -->|"selectFinanceSettings"| QuoteModule
    SettingsSelectors -->|"selectFinanceSettings"| PaymentModule
    SettingsSelectors -->|"useDate, etc."| UIComponents
```

Sources:
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:14-35]()
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:14-35]()
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:1-60]()
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx:1-89]()

## Settings Categories

The IDURAR ERP/CRM system organizes settings into five main categories, each serving a specific purpose in configuring the application.

### General Settings

General Settings control fundamental aspects of the application behavior, including:

1. **Date Format**: Controls how dates are displayed throughout the application
2. **Company Email**: Sets the primary email address for the company

```
Date format options include:
- DD/MM/YYYY
- MM/DD/YYYY
- YYYY-MM-DD
- And many more international formats
```

These settings affect date display across all modules and documents (invoices, quotes, etc.).

Sources:
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx:11-87]()
- [frontend/src/pages/Settings/GeneralSettings.jsx:1-25]()

### Company Settings

Company Settings store the organization's business information used in documents and communications. This includes company name, address, and other business details that appear in generated documents.

Sources:
- [frontend/src/pages/Settings/Settings.jsx:31-35]()

### Company Logo Settings

This section allows users to upload and manage the company logo that appears on invoices, quotes, and other documents.

Sources:
- [frontend/src/pages/Settings/Settings.jsx:36-41]()

### Money Format Settings

Money Format Settings control how currency values are displayed throughout the application. This includes:

1. Currency symbol
2. Decimal separator
3. Thousands separator
4. Number of decimal places

These settings ensure that monetary values are formatted consistently according to the organization's requirements.

Sources:
- [frontend/src/pages/Settings/MoneyFormatSettings.jsx:1-24]()
- [frontend/src/pages/Settings/Settings.jsx:42-47]()

### Finance Settings

Finance Settings manage numerical sequences and other finance-related configurations:

1. **Last Invoice Number**: Controls the auto-incrementing invoice numbering
2. **Last Quote Number**: Controls the auto-incrementing quote numbering
3. **Last Payment Number**: Controls the auto-incrementing payment numbering

These settings ensure that new documents receive appropriate sequential numbers.

Sources:
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:1-60]()
- [frontend/src/pages/Settings/Settings.jsx:48-53]()

### Tax Settings

While not directly in the main settings tabs, Tax settings are closely related to finance configurations:

1. **Tax Name**: Descriptive name for the tax (e.g., "VAT", "Sales Tax")
2. **Tax Value**: Percentage value of the tax (0-100%)
3. **Default**: Whether this tax is selected by default in new invoices/quotes
4. **Enabled**: Whether this tax is active and available for selection

Tax settings are used in invoice and quote creation to calculate totals.

Sources:
- [frontend/src/pages/Taxes/index.jsx:1-124]()
- [frontend/src/forms/TaxForm.jsx:1-64]()

## UI Implementation

The Settings module uses a tabbed interface to organize different setting categories. The implementation leverages several key components:

### TabsContent Component

The `TabsContent` component creates a vertically tabbed interface with:
- Tabs displayed on the right side
- Content displayed in the main area
- Page title displayed in a top card

```mermaid
graph TD
    subgraph "TabsContent Component"
        TabsComponent["Tabs Component"]
        SettingsLayout["SettingsLayout"]
        RightMenu["RightMenu"]
    end

    subgraph "Content Sections"
        GeneralSettingsContent["General Settings Content"]
        CompanySettingsContent["Company Settings Content"]
        LogoSettingsContent["Logo Settings Content"]
        MoneyFormatContent["Money Format Content"]
        FinanceSettingsContent["Finance Settings Content"]
    end

    TabsComponent -->|"Renders"| RightMenu
    TabsComponent -->|"Renders"| SettingsLayout
    
    RightMenu -->|"Shows Tab Labels"| TabLabels["Tab Labels with Icons"]
    SettingsLayout -->|"Contains active tab content"| ActiveContent["Active Tab Content"]
    
    ActiveContent -->|"Can be"| GeneralSettingsContent
    ActiveContent -->|"Can be"| CompanySettingsContent
    ActiveContent -->|"Can be"| LogoSettingsContent
    ActiveContent -->|"Can be"| MoneyFormatContent
    ActiveContent -->|"Can be"| FinanceSettingsContent
```

Sources:
- [frontend/src/components/TabsContent/TabsContent.jsx:52-82]()
- [frontend/src/pages/Settings/Settings.jsx:23-58]()

## Integration with Other Modules

Settings configured in the Settings module affect various parts of the application. Here are key integrations:

### Settings Usage in Forms

Forms for invoices, quotes, and payments rely on settings for default values and formatting:

1. **Invoice and Quote Forms**:
   - Use finance settings to get the next invoice/quote number
   - Use date format settings for date display
   - Apply tax settings from the tax module

```javascript
// Simplified example of how settings are used in forms
const { last_invoice_number } = useSelector(selectFinanceSettings);
const { dateFormat } = useDate(); // Date formatting from settings
const [lastNumber, setLastNumber] = useState(() => last_invoice_number + 1);
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:22-40]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:22-41]()

### Settings Access Pattern

Settings are primarily accessed through Redux selectors:

```mermaid
graph LR
    subgraph "Components"
        InvoiceForm["InvoiceForm"]
        QuoteForm["QuoteForm"]
        OtherComponents["Other Components"]
    end

    subgraph "Redux"
        SettingsSelectors["Settings Selectors"]
        SettingsState["Settings State"]
    end

    subgraph "Settings Module"
        SettingsForms["Settings Forms"]
    end

    InvoiceForm -->|"useSelector(selectFinanceSettings)"| SettingsSelectors
    QuoteForm -->|"useSelector(selectFinanceSettings)"| SettingsSelectors
    OtherComponents -->|"useSelector(otherSelectors)"| SettingsSelectors
    
    SettingsSelectors -->|"Select from"| SettingsState
    SettingsForms -->|"Update"| SettingsState
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:36]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:35]()

## Settings Impact on Business Logic

Settings configure critical business logic throughout the application:

### Document Numbering

Finance settings control the auto-incrementing document numbers, ensuring:
- Unique sequential numbering for invoices, quotes, and payments
- Proper year designation for documents
- Correct display in document forms and PDFs

### Tax Calculations

Tax settings determine:
- Available tax rates for selection
- Default tax values applied to new documents
- Tax calculation formulas for invoices and quotes

Example of tax calculation in forms:
```javascript
// Tax calculation logic
useEffect(() => {
  const currentTotal = calculate.add(calculate.multiply(subTotal, taxRate), subTotal);
  setTaxTotal(Number.parseFloat(calculate.multiply(subTotal, taxRate)));
  setTotal(Number.parseFloat(currentTotal));
}, [subTotal, taxRate]);
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:54-58]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:54-58]()

## Conclusion

The Settings and Configuration module serves as a central hub for customizing the IDURAR ERP/CRM system. By providing a well-organized, tabbed interface for different setting categories, it allows users to configure the system according to their specific business requirements. The settings defined here propagate throughout the application, affecting everything from UI appearance to critical business logic like document numbering and tax calculations.

Configuration changes are stored persistently and retrieved via Redux selectors, ensuring that all components can access the latest settings. This architecture provides a clean separation between the settings interface and the application modules that consume these settings.

---

# Page: UI Components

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

# Page: Form Components

# Form Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/forms/AdminForm.jsx](frontend/src/forms/AdminForm.jsx)
- [frontend/src/forms/CustomerForm.jsx](frontend/src/forms/CustomerForm.jsx)
- [frontend/src/forms/EmployeeForm.jsx](frontend/src/forms/EmployeeForm.jsx)
- [frontend/src/forms/TaxForm.jsx](frontend/src/forms/TaxForm.jsx)
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx](frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx)
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx](frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx)
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx](frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx)
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx](frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx)
- [frontend/src/pages/Taxes/index.jsx](frontend/src/pages/Taxes/index.jsx)
- [frontend/src/redux/settings/index.js](frontend/src/redux/settings/index.js)

</details>



## Purpose and Scope

This document details the form components used throughout the IDURAR ERP/CRM system. It covers common form patterns, specialized form implementations, validation techniques, and integration with the system's internationalization framework. For information about data display components, please see [DataTable Component](#5.2).

## Form Component Architecture

The IDURAR form system builds upon the Ant Design (antd) form components, adding custom implementations, validation logic, and specialized forms for various entity types in the ERP/CRM system.

```mermaid
graph TD
    subgraph "Base Components"
        AntdForm["antd Form"]
        FormItem["Form.Item"]
        StandardInputs["Standard Inputs<br/>(Input, Select, DatePicker)"]
        CustomInputs["Custom Inputs<br/>(MoneyInputFormItem, AutoCompleteAsync)"]
    end

    subgraph "Entity-Specific Forms"
        InvoiceForm["InvoiceForm"]
        QuoteForm["QuoteForm"]
        CustomerForm["CustomerForm"]
        EmployeeForm["EmployeeForm"]
        AdminForm["AdminForm"]
        TaxForm["TaxForm"]
        SettingsForm["Settings Forms"]
    end

    subgraph "Integration"
        I18n["Internationalization<br/>(useLanguage)"]
        Validation["Validation Rules"]
        ItemRow["Dynamic Item Rows"]
    end

    AntdForm --> FormItem
    FormItem --> StandardInputs
    FormItem --> CustomInputs
    
    StandardInputs --> InvoiceForm
    StandardInputs --> QuoteForm
    StandardInputs --> CustomerForm
    StandardInputs --> EmployeeForm
    StandardInputs --> AdminForm
    StandardInputs --> TaxForm
    StandardInputs --> SettingsForm
    
    CustomInputs --> InvoiceForm
    CustomInputs --> QuoteForm
    
    I18n --> FormItem
    Validation --> FormItem
    ItemRow --> InvoiceForm
    ItemRow --> QuoteForm
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:1-286]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:1-289]()
- [frontend/src/forms/CustomerForm.jsx:1-109]()
- [frontend/src/forms/EmployeeForm.jsx:1-147]()
- [frontend/src/forms/AdminForm.jsx:1-127]()
- [frontend/src/forms/TaxForm.jsx:1-65]()

## Core Form Components

IDURAR uses several core form components that serve as building blocks for all form implementations in the system.

### Form.Item

`Form.Item` is the fundamental building block of all forms in the system. It wraps input components with labels, validation rules, and error display logic.

Key characteristics:
- Translation-ready labels using the `translate` function from `useLanguage`
- Standardized validation rules
- Consistent layout and styling

Example of a typical Form.Item:

```jsx
<Form.Item
  name="email"
  label={translate('email')}
  rules={[
    {
      type: 'email',
    },
    {
      required: true,
    },
  ]}
>
  <Input />
</Form.Item>
```

Sources:
- [frontend/src/forms/CustomerForm.jsx:89-105]()
- [frontend/src/forms/EmployeeForm.jsx:72-99]()

### Custom Input Components

The system implements several custom input components that extend the standard Ant Design inputs:

1. **MoneyInputFormItem**: Specialized input for monetary values
2. **AutoCompleteAsync**: Asynchronous autocomplete component that fetches options from the server
3. **SelectAsync**: Similar to AutoCompleteAsync but implemented as a dropdown selector

```mermaid
graph TD
    subgraph "Custom Form Components"
        MoneyInput["MoneyInputFormItem"]
        AutoComplete["AutoCompleteAsync"]
        SelectAsync["SelectAsync"]
    end
    
    subgraph "Usage in Forms"
        QuoteForm["QuoteForm"]
        InvoiceForm["InvoiceForm"]
    end
    
    subgraph "Integration Points"
        API["API Client"]
        Redux["Redux Store"]
    end
    
    MoneyInput --> QuoteForm
    MoneyInput --> InvoiceForm
    AutoComplete --> QuoteForm
    AutoComplete --> InvoiceForm
    SelectAsync --> QuoteForm
    SelectAsync --> InvoiceForm
    
    AutoComplete --> API
    SelectAsync --> API
    
    QuoteForm --> Redux
    InvoiceForm --> Redux
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:13-14]()
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:236-238]()
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:249-261]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:13-14]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:238-240]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:251-263]()

## Specialized Forms

The system includes several specialized form implementations for different entity types.

### Invoice and Quote Forms

Invoice and Quote forms share a similar structure and are among the most complex form implementations in the system. They include:

- Client selection with AutoCompleteAsync
- Date fields using DatePicker
- Dynamic item rows using Form.List
- Tax calculation
- Total calculation based on items and tax

Key components of these forms:

1. Form header with client and metadata fields
2. Dynamic item list with add/remove capability
3. Calculation section with subtotal, tax, and total

```mermaid
flowchart TD
    subgraph "InvoiceForm/QuoteForm Structure"
        FormHeader["Form Header Section<br/>(Client, Number, Date, etc.)"]
        ItemListHeader["Item List Header"]
        ItemList["Dynamic Item List<br/>(Form.List)"]
        AddField["Add Field Button"]
        Calculation["Calculation Section<br/>(Subtotal, Tax, Total)"]
        SubmitButton["Submit Button"]
    end

    subgraph "Component Integration"
        AutoComplete["AutoCompleteAsync<br/>(Client Selection)"]
        ItemRow["ItemRow Component"]
        SelectAsync["SelectAsync<br/>(Tax Selection)"]
        MoneyInput["MoneyInputFormItem"]
    end

    subgraph "Data Flow"
        ItemCalculation["Item Calculations"]
        TaxCalculation["Tax Calculations"]
        TotalCalculation["Total Calculation"]
    end

    FormHeader --> AutoComplete
    ItemList --> ItemRow
    ItemList --> AddField
    Calculation --> SelectAsync
    Calculation --> MoneyInput
    
    ItemRow --> ItemCalculation
    ItemCalculation --> TaxCalculation
    TaxCalculation --> TotalCalculation
    TotalCalculation --> Calculation
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:66-285]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:66-287]()

### Customer and Employee Forms

Customer and Employee forms are simpler than Invoice/Quote forms but still follow the same patterns:

- Standard form fields with validation
- Internationalized labels
- Consistent layout and styling

CustomerForm example fields:
- Company name
- Manager name and surname
- Phone number with validation
- Email with validation

EmployeeForm example fields:
- Name and surname
- Birthday with DatePicker
- Gender with Select
- Email and phone with validation
- Department and position
- Address information

Sources:
- [frontend/src/forms/CustomerForm.jsx:6-108]()
- [frontend/src/forms/EmployeeForm.jsx:8-146]()

### Admin and Settings Forms

Admin forms handle user management, while Settings forms handle system configuration:

AdminForm key features:
- Role-based fields with conditional rendering
- Password field handling for new vs. update forms
- User status toggle (enabled/disabled)

Settings Forms key features:
- Configuration options with appropriate input types
- Dynamic form generation based on config (FinanceSettingsModule)
- Support for various data types (string, number, boolean, array)

Sources:
- [frontend/src/forms/AdminForm.jsx:19-126]()
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx:7-89]()
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:5-60]()

## Form Validation Strategies

The IDURAR system employs several validation strategies:

1. **Built-in validation rules**: Using Ant Design's rule system
   - Required fields
   - Type validation (email, number)
   - Min/max values

2. **Custom validators**: Functions that perform complex validation
   - Phone number validation using regex patterns
   - Empty string validation

Example of custom validation:

```jsx
// Phone number validation
{
  pattern: validatePhoneNumber,
  message: 'Please enter a valid phone number',
}

// Empty string validation
const validateEmptyString = (_, value) => {
  if (value && value.trim() === '') {
    return Promise.reject(new Error('Field cannot be empty'));
  }
  return Promise.resolve();
};
```

Sources:
- [frontend/src/forms/CustomerForm.jsx:8-14]()
- [frontend/src/forms/CustomerForm.jsx:73-84]()
- [frontend/src/forms/EmployeeForm.jsx:89-96]()

## Form Integration with System Components

Forms in IDURAR are tightly integrated with several other system components:

### Internationalization Integration

All form labels and validation messages use the `translate` function from `useLanguage` to provide multilingual support.

```jsx
const translate = useLanguage();

<Form.Item
  label={translate('email')}
  name="email"
  rules={[
    {
      required: true,
      message: translate('validation.required'),
    },
  ]}
>
```

Sources:
- [frontend/src/forms/CustomerForm.jsx:7]()
- [frontend/src/forms/EmployeeForm.jsx:9]()
- [frontend/src/forms/AdminForm.jsx:20]()

### Redux Integration

Forms interact with Redux for:
- Initial data population
- Form submission
- State updates

The Invoice and Quote forms, for example, use values from the Redux store for initial field values:

```jsx
const { last_invoice_number } = useSelector(selectFinanceSettings);
const [lastNumber, setLastNumber] = useState(() => last_invoice_number + 1);
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:14]()
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:23-40]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:23-40]()

### Dynamic Form Structures

The system supports dynamic form structures with:

1. **Form.List**: For repeating item sections in Invoice and Quote forms
2. **Conditional rendering**: For showing/hiding fields based on form state
3. **Dynamic field generation**: For settings forms with configurable fields

Example of Form.List usage:

```jsx
<Form.List name="items">
  {(fields, { add, remove }) => (
    <>
      {fields.map((field) => (
        <ItemRow key={field.key} remove={remove} field={field} current={current}></ItemRow>
      ))}
      <Form.Item>
        <Button
          type="dashed"
          onClick={() => add()}
          block
          icon={<PlusOutlined />}
          ref={addField}
        >
          {translate('Add field')}
        </Button>
      </Form.Item>
    </>
  )}
</Form.List>
```

Sources:
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:193-213]()
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:195-215]()
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:28-57]()

## Summary

The form component system in IDURAR provides a consistent, flexible foundation for all data entry operations across the application. Building on Ant Design's form capabilities, it adds specialized components, validation strategies, and integration with other system components to create a cohesive user experience.

Key strengths of the form system include:
- Consistent styling and behavior across the application
- Robust validation strategies
- Internationalization support
- Integration with state management
- Support for complex, dynamic form structures

---

# Page: DataTable Component

# DataTable Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/DataTable/DataTable.jsx](frontend/src/components/DataTable/DataTable.jsx)
- [frontend/src/components/SelectAsync/index.jsx](frontend/src/components/SelectAsync/index.jsx)
- [frontend/src/components/SelectTag/index.jsx](frontend/src/components/SelectTag/index.jsx)
- [frontend/src/forms/DynamicForm/index.jsx](frontend/src/forms/DynamicForm/index.jsx)
- [frontend/src/modules/ErpPanelModule/DataTable.jsx](frontend/src/modules/ErpPanelModule/DataTable.jsx)
- [frontend/src/modules/ErpPanelModule/ReadItem.jsx](frontend/src/modules/ErpPanelModule/ReadItem.jsx)
- [frontend/src/modules/ErpPanelModule/UpdateItem.jsx](frontend/src/modules/ErpPanelModule/UpdateItem.jsx)
- [frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx](frontend/src/modules/InvoiceModule/RecordPaymentModule/components/Payment.jsx)
- [frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx](frontend/src/modules/PaymentModule/ReadPaymentModule/components/ReadItem.jsx)
- [frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx](frontend/src/modules/PaymentModule/UpdatePaymentModule/components/Payment.jsx)
- [frontend/src/modules/SettingModule/CompanySettingsModule/SettingsForm.jsx](frontend/src/modules/SettingModule/CompanySettingsModule/SettingsForm.jsx)
- [frontend/src/modules/SettingModule/MoneyFormatSettingsModule/SettingsForm.jsx](frontend/src/modules/SettingModule/MoneyFormatSettingsModule/SettingsForm.jsx)
- [frontend/src/modules/SettingModule/components/SetingsSection.jsx](frontend/src/modules/SettingModule/components/SetingsSection.jsx)
- [frontend/src/modules/SettingModule/components/UpdateSettingModule.jsx](frontend/src/modules/SettingModule/components/UpdateSettingModule.jsx)
- [frontend/src/pages/Customer/config.js](frontend/src/pages/Customer/config.js)
- [frontend/src/pages/Invoice/index.jsx](frontend/src/pages/Invoice/index.jsx)
- [frontend/src/pages/Quote/index.jsx](frontend/src/pages/Quote/index.jsx)
- [frontend/src/request/errorHandler.js](frontend/src/request/errorHandler.js)
- [frontend/src/request/request.js](frontend/src/request/request.js)
- [frontend/src/utils/countryList.js](frontend/src/utils/countryList.js)
- [frontend/src/utils/dataStructure.jsx](frontend/src/utils/dataStructure.jsx)

</details>



The DataTable component is a core UI element in the IDURAR ERP/CRM system that provides a standardized interface for displaying, filtering, and interacting with tabular data across the application. It serves as the primary interface for users to view and manage various business entities such as invoices, quotes, payments, and clients.

For information about form components that work with the DataTable, see [Form Components](#5.1). For information about the containing panel components, see [ERP Panel Components](#5.3).

## Component Architecture

The IDURAR system implements two main variants of the DataTable component:

1. **ERP-specific DataTable** - Located in `ErpPanelModule/DataTable.jsx`, used for ERP-related entities
2. **Generic CRUD DataTable** - Located in `components/DataTable/DataTable.jsx`, used for general CRUD operations

Both implementations are built on top of Ant Design's Table component and follow a configuration-based approach, allowing different entity types to reuse the same component structure with entity-specific settings.

```mermaid
graph TD
    subgraph "Component Hierarchy"
        AntTable["Ant Design Table"] --> BaseDataTable["Base DataTable Functionality"]
        BaseDataTable --> ErpDataTable["ErpPanelModule/DataTable.jsx"]
        BaseDataTable --> CrudDataTable["components/DataTable/DataTable.jsx"]
        ErpDataTable --> EntitySpecific["Entity-Specific DataTables"]
        EntitySpecific --> InvoiceDataTable["InvoiceDataTableModule"]
        EntitySpecific --> QuoteDataTable["QuoteDataTableModule"]
        EntitySpecific --> PaymentDataTable["PaymentDataTableModule"]
    end
```

Sources: [frontend/src/modules/ErpPanelModule/DataTable.jsx:42-216](). [frontend/src/components/DataTable/DataTable.jsx:42-214]().

## Data Flow

The DataTable component integrates with Redux for state management and communicates with the backend API to fetch and manipulate data.

```mermaid
sequenceDiagram
    participant User
    participant DataTable
    participant Redux
    participant ApiClient
    participant Backend
    
    User->>DataTable: Interact (pagination, filter, sort)
    DataTable->>Redux: Dispatch action (erp.list/crud.list)
    Redux->>ApiClient: HTTP request via request.js
    ApiClient->>Backend: API call
    Backend->>ApiClient: Response data
    ApiClient->>Redux: Update state
    Redux->>DataTable: Updated data via selector
    DataTable->>User: Render updated table
```

Sources: [frontend/src/modules/ErpPanelModule/DataTable.jsx:152-157](). [frontend/src/request/request.js:155-171]().

## Core Features

### 1. Data Display and Pagination

The DataTable handles pagination through the Ant Design Table's built-in pagination features:

```jsx
<Table
  columns={dataTableColumns}
  rowKey={(item) => item._id}
  dataSource={dataSource}
  pagination={pagination}
  loading={listIsLoading}
  onChange={handelDataTableLoad}
  scroll={{ x: true }}
/>
```

Pagination events trigger data fetching through Redux actions:

```jsx
const handelDataTableLoad = (pagination) => {
  const options = { page: pagination.current || 1, items: pagination.pageSize || 10 };
  dispatch(erp.list({ entity, options }));
};
```

Sources: [frontend/src/modules/ErpPanelModule/DataTable.jsx:205-213](). [frontend/src/modules/ErpPanelModule/DataTable.jsx:154-157]().

### 2. Search and Filtering

The DataTable includes search and filter functionality through `AutoCompleteAsync`, which enables users to search by specific fields:

```jsx
<AutoCompleteAsync
  key={`${uniqueId()}`}
  entity={searchConfig?.entity}
  displayLabels={['name']}
  searchFields={'name'}
  onChange={filterTable}
/>
```

When a user inputs a search term, it triggers a filtered query to the backend:

```jsx
const filterTable = (value) => {
  const options = { equal: value, filter: searchConfig?.entity };
  dispatch(erp.list({ entity, options }));
};
```

Sources: [frontend/src/modules/ErpPanelModule/DataTable.jsx:184-193](). [frontend/src/modules/ErpPanelModule/DataTable.jsx:171-174]().

### 3. Row Actions

Each row in the DataTable includes a dropdown menu with actions like View, Edit, Delete, and Download:

```jsx
<Dropdown
  menu={{
    items,
    onClick: ({ key }) => {
      switch (key) {
        case 'read':
          handleRead(record);
          break;
        case 'edit':
          handleEdit(record);
          break;
        case 'download':
          handleDownload(record);
          break;
        case 'delete':
          handleDelete(record);
          break;
        // ...more actions
      }
    },
  }}
  trigger={['click']}
>
  <EllipsisOutlined />
</Dropdown>
```

Sources: [frontend/src/modules/ErpPanelModule/DataTable.jsx:115-147]().

## Configuration

The DataTable's behavior and appearance are highly configurable through a `config` object passed as a prop. This enables different entity types to reuse the same component with their specific settings.

### Configuration Object Structure

| Property | Description |
|----------|-------------|
| `entity` | Entity type identifier (e.g., "invoice", "quote") |
| `dataTableColumns` | Array of column definitions |
| `DATATABLE_TITLE` | Title displayed in the page header |
| `ADD_NEW_ENTITY` | Label for the "Add New" button |
| `disableAdd` | Boolean to disable the "Add New" button |
| `searchConfig` | Configuration for search functionality |
| `deleteModalLabels` | Labels to display in the delete confirmation modal |

Here's an example of a configuration for Invoice DataTable:

```jsx
const config = {
  entity: 'invoice',
  DATATABLE_TITLE: translate('invoice_list'),
  ADD_NEW_ENTITY: translate('add_new_invoice'),
  ENTITY_NAME: translate('invoice'),
  dataTableColumns: [
    // Column definitions for invoices
  ],
  searchConfig: {
    entity: 'client',
    displayLabels: ['name'],
    searchFields: 'name',
  },
  deleteModalLabels: ['number', 'client.name'],
};
```

Sources: [frontend/src/pages/Invoice/index.jsx:21-82](). [frontend/src/pages/Invoice/index.jsx:93-102]().

## Column Configuration

The DataTable columns can be configured in two ways:

1. **Direct column definition** - Explicitly define columns with their properties
2. **Field-based generation** - Use a `fields` object to automatically generate columns

### Direct Column Definition

```jsx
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
    title: translate('Date'),
    dataIndex: 'date',
    render: (date) => dayjs(date).format(dateFormat),
  },
  {
    title: translate('Total'),
    dataIndex: 'total',
    onCell: () => ({
      style: {
        textAlign: 'right',
        whiteSpace: 'nowrap',
        direction: 'ltr',
      },
    }),
    render: (total, record) => moneyFormatter({ amount: total, currency_code: record.currency }),
  },
];
```

Sources: [frontend/src/pages/Invoice/index.jsx:21-81]().

### Field-based Generation

For simpler use cases, columns can be generated from a `fields` object:

```jsx
let dispatchColumns = [];
if (fields) {
  dispatchColumns = [...dataForTable({ fields, translate, moneyFormatter, dateFormat })];
} else {
  dispatchColumns = [...dataTableColumns];
}
```

The `dataForTable` utility handles converting fields into column definitions with appropriate rendering for different data types:

```jsx
// Simplified version of the dataForTable utility
export function dataForTable({ fields, translate, moneyFormatter, dateFormat }) {
  let columns = [];
  
  Object.keys(fields).forEach((key) => {
    let field = fields[key];
    
    // Different rendering based on field type
    switch(field.type) {
      case 'currency':
        // Handle currency formatting
        break;
      case 'date':
        // Handle date formatting
        break;
      // etc.
    }
  });
  
  return columns;
}
```

Sources: [frontend/src/components/DataTable/DataTable.jsx:99-104](). [frontend/src/utils/dataStructure.jsx:23-206]().

## Implementation Differences

### ERP DataTable vs. CRUD DataTable

Both DataTable implementations share a similar structure and behavior, but there are key differences:

| Feature | ERP DataTable | CRUD DataTable |
|---------|---------------|---------------|
| Redux Slice | Uses `erp` slice | Uses `crud` slice |
| Context | Integrates with ErpContext | Integrates with CrudContext |
| Actions | Includes ERP-specific actions (e.g., download PDF) | Focuses on basic CRUD operations |
| Entity Types | Used for invoices, quotes, payments | Used for settings, clients, etc. |

The ERP DataTable connects to Redux via:

```jsx
const { result: listResult, isLoading: listIsLoading } = useSelector(selectListItems);
const dispatch = useDispatch();
dispatch(erp.list({ entity, options }));
```

While the CRUD DataTable uses:

```jsx
const { result: listResult, isLoading: listIsLoading } = useSelector(selectListItems);
const dispatch = useDispatch();
dispatch(crud.list({ entity, options }));
```

Sources: [frontend/src/modules/ErpPanelModule/DataTable.jsx:48-152](). [frontend/src/components/DataTable/DataTable.jsx:149-152](). [frontend/src/components/DataTable/DataTable.jsx:156-157]().

## Entity-Specific DataTable Modules

For each main entity in the system, there's a specialized DataTable module that extends the base DataTable functionality:

- **InvoiceDataTableModule** - For invoices with payment status, totals, etc.
- **QuoteDataTableModule** - For quotes with expiration dates, conversion options
- **PaymentDataTableModule** - For payments with transaction details

These modules provide entity-specific column definitions, formatting, and actions.

```mermaid
graph TD
    subgraph "Entity Data Flow"
        A["Entity Config (Invoice/Quote/Payment)"] --> B["Entity DataTable Module"]
        B --> C["Base DataTable Component"]
        C --> D["Ant Design Table"]
        D --> E["User Interface"]
        
        F["Backend API"] --> G["Redux Store"] --> C
    end
```

Sources: [frontend/src/pages/Invoice/index.jsx:7-105](). [frontend/src/pages/Quote/index.jsx:4-96]().

## Error Handling

The DataTable implements comprehensive error handling through integration with the request error handler:

```jsx
const errorHandler = (error) => {
  if (!navigator.onLine) {
    // Handle offline state
    notification.error({
      message: 'No internet connection',
      description: 'Cannot connect to the Internet, Check your internet network',
    });
  } else if (response && response.status) {
    // Handle API errors
    notification.error({
      message: `Request error ${status}`,
      description: errorText,
    });
  }
  // Handle authentication errors
  if (response?.data?.error?.name === 'JsonWebTokenError') {
    window.localStorage.removeItem('auth');
    window.localStorage.removeItem('isLogout');
    window.location.href = '/logout';
  }
};
```

Sources: [frontend/src/request/errorHandler.js:4-101]().

## Usage Examples

### Creating an Invoice DataTable

```jsx
// In frontend/src/pages/Invoice/index.jsx
export default function Invoice() {
  const translate = useLanguage();
  const { dateFormat } = useDate();
  const entity = 'invoice';
  const { moneyFormatter } = useMoney();

  const searchConfig = {
    entity: 'client',
    displayLabels: ['name'],
    searchFields: 'name',
  };
  
  const dataTableColumns = [
    // Column definitions
  ];

  const config = {
    entity,
    PANEL_TITLE: translate('invoice'),
    DATATABLE_TITLE: translate('invoice_list'),
    ADD_NEW_ENTITY: translate('add_new_invoice'),
    ENTITY_NAME: translate('invoice'),
    dataTableColumns,
    searchConfig,
    deleteModalLabels: ['number', 'client.name'],
  };

  return <InvoiceDataTableModule config={config} />;
}
```

Sources: [frontend/src/pages/Invoice/index.jsx:9-104]().

## Conclusion

The DataTable component is a foundational element of the IDURAR ERP/CRM system's user interface. It provides a consistent, flexible, and powerful way to display and interact with data throughout the application. By leveraging configuration-based customization and integrating deeply with Redux and the API layer, the DataTable delivers a seamless user experience for managing business entities.

Its architecture enables reuse across different entity types while maintaining entity-specific behaviors and displays, demonstrating the system's commitment to both consistency and specialization where appropriate.

Sources: [frontend/src/modules/ErpPanelModule/DataTable.jsx:42-216](). [frontend/src/components/DataTable/DataTable.jsx:42-214]().

---

# Page: ERP Panel Components

# ERP Panel Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [frontend/src/components/CreateForm/index.jsx](frontend/src/components/CreateForm/index.jsx)
- [frontend/src/components/CrudModal/index.jsx](frontend/src/components/CrudModal/index.jsx)
- [frontend/src/components/DeleteModal/index.jsx](frontend/src/components/DeleteModal/index.jsx)
- [frontend/src/components/SidePanel/index.jsx](frontend/src/components/SidePanel/index.jsx)
- [frontend/src/components/UpdateForm/index.jsx](frontend/src/components/UpdateForm/index.jsx)
- [frontend/src/layout/CrudLayout/index.jsx](frontend/src/layout/CrudLayout/index.jsx)
- [frontend/src/layout/ErpLayout/index.jsx](frontend/src/layout/ErpLayout/index.jsx)
- [frontend/src/modules/ErpPanelModule/CreateItem.jsx](frontend/src/modules/ErpPanelModule/CreateItem.jsx)
- [frontend/src/modules/ErpPanelModule/DeleteItem.jsx](frontend/src/modules/ErpPanelModule/DeleteItem.jsx)
- [frontend/src/modules/ErpPanelModule/ItemRow.jsx](frontend/src/modules/ErpPanelModule/ItemRow.jsx)
- [frontend/src/modules/ProfileModule/components/PasswordModal.jsx](frontend/src/modules/ProfileModule/components/PasswordModal.jsx)
- [frontend/src/pages/Invoice/InvoiceCreate.jsx](frontend/src/pages/Invoice/InvoiceCreate.jsx)
- [frontend/src/pages/Invoice/InvoiceRead.jsx](frontend/src/pages/Invoice/InvoiceRead.jsx)
- [frontend/src/pages/Invoice/InvoiceUpdate.jsx](frontend/src/pages/Invoice/InvoiceUpdate.jsx)
- [frontend/src/utils/helpers.js](frontend/src/utils/helpers.js)

</details>



This document details the core UI components used for creating, reading, updating, and deleting (CRUD) ERP entities in the IDURAR ERP/CRM system. These components provide a consistent interface for managing entities such as invoices, quotes, payments, and clients. For information about specific form components, see [Form Components](#5.1), and for information about data tables, see [DataTable Component](#5.2).

## Overview of ERP Panel Components

The ERP Panel Components are a set of reusable React components that work together to provide a cohesive user interface for managing ERP entities. These components handle the presentation layer of CRUD operations and are designed to be flexible and configurable for different entity types.

```mermaid
graph TD
    subgraph "ERP Panel Components"
        CreateItem["CreateItem Component"]
        DeleteItem["DeleteItem Component"]
        ItemRow["ItemRow Component"]
        SidePanel["SidePanel Component"]
    end
    
    subgraph "Supporting Components"
        CreateForm["CreateForm Component"]
        UpdateForm["UpdateForm Component"]
        DeleteModal["DeleteModal Component"]
        CollapseBox["CollapseBox Component"]
    end
    
    subgraph "Layouts"
        ErpLayout["ErpLayout"]
        CrudLayout["CrudLayout"]
    end
    
    subgraph "State Management"
        ReduxStore["Redux Store"]
        ErpContext["ErpContext"]
        CrudContext["CrudContext"]
    end
    
    CreateItem --> ItemRow
    CreateItem --> ReduxStore
    DeleteItem --> ReduxStore
    
    SidePanel --> CollapseBox
    
    CrudLayout --> SidePanel
    CrudLayout --> ErpLayout
    
    CreateForm --> ReduxStore
    UpdateForm --> ReduxStore
    DeleteModal --> ReduxStore
    
    CreateItem --> ErpContext
    DeleteItem --> ErpContext
    CreateForm --> CrudContext
    UpdateForm --> CrudContext
    DeleteModal --> CrudContext
```

Sources:
- [frontend/src/modules/ErpPanelModule/CreateItem.jsx]()
- [frontend/src/modules/ErpPanelModule/ItemRow.jsx]()
- [frontend/src/modules/ErpPanelModule/DeleteItem.jsx]()
- [frontend/src/components/SidePanel/index.jsx]()
- [frontend/src/layout/ErpLayout/index.jsx]()
- [frontend/src/layout/CrudLayout/index.jsx]()
- [frontend/src/components/CreateForm/index.jsx]()
- [frontend/src/components/UpdateForm/index.jsx]()
- [frontend/src/components/DeleteModal/index.jsx]()

## Component Hierarchy and Relationships

The following diagram shows the hierarchy and relationships between the ERP Panel Components and how they integrate with other parts of the system:

```mermaid
flowchart TD
    subgraph "Page Components"
        InvoiceCreate["InvoiceCreate/Update/Read Page"]
    end
    
    subgraph "Module Components"
        CreateInvoiceModule["CreateInvoiceModule"]
    end
    
    subgraph "ERP Panel Components"
        CreateItem["CreateItem"]
        ItemRow["ItemRow"]
        DeleteItem["DeleteItem"]
    end
    
    subgraph "Layout Components"
        ErpLayout["ErpLayout"]
        CrudLayout["CrudLayout"]
        SidePanel["SidePanel"]
    end
    
    subgraph "Form Components"
        CustomForm["Entity-specific Form"]
    end
    
    InvoiceCreate --> CreateInvoiceModule
    CreateInvoiceModule --> ErpLayout
    CreateInvoiceModule --> CrudLayout
    CreateInvoiceModule --> CreateItem
    
    CrudLayout --> SidePanel
    
    CreateItem --> CustomForm
    CustomForm --> ItemRow
    
    CreateItem -.-> DeleteItem
```

Sources:
- [frontend/src/pages/Invoice/InvoiceCreate.jsx]()
- [frontend/src/pages/Invoice/InvoiceRead.jsx]()
- [frontend/src/pages/Invoice/InvoiceUpdate.jsx]()
- [frontend/src/modules/ErpPanelModule/CreateItem.jsx]()
- [frontend/src/layout/CrudLayout/index.jsx]()
- [frontend/src/layout/ErpLayout/index.jsx]()

## Core Components

### CreateItem Component

The `CreateItem` component is the primary component for creating new ERP entities. It handles form submission, validation, and calculations for entity-specific data (such as invoice or quote totals).

Key features:
- Provides a form interface for creating new entities
- Handles form submission and data processing
- Calculates subtotals and totals for entities with line items
- Redirects to the entity detail view upon successful creation

```jsx
// Usage example from Entity Create Pages
<CreateItem config={configPage} CreateForm={CustomEntityForm} />
```

The component takes two important props:
- `config`: Contains entity type and labels
- `CreateForm`: The entity-specific form component

Below is the internal structure of the CreateItem component:

```mermaid
flowchart TD
    CreateItem["CreateItem Component"]
    SaveForm["SaveForm Component"]
    PageHeader["PageHeader"]
    Form["Form"]
    EntityForm["Entity Form Component"]
    Redux["Redux Store"]
    
    CreateItem --> PageHeader
    CreateItem --> Form
    PageHeader --> SaveForm
    Form --> EntityForm
    
    CreateItem --> Redux
    
    Form -- "onFinish" --> onSubmit["onSubmit Function"]
    Form -- "onValuesChange" --> handelValuesChange["Calculate Totals"]
    
    onSubmit --> Redux
```

Sources:
- [frontend/src/modules/ErpPanelModule/CreateItem.jsx]()

### ItemRow Component

The `ItemRow` component represents a single line item in a form, primarily used for invoice and quote items. It handles individual item calculations and rendering.

Key features:
- Renders form fields for item name, description, quantity, price, and total
- Calculates line item totals automatically
- Provides a delete button to remove the line item

```mermaid
flowchart TD
    ItemRow["ItemRow Component"]
    
    subgraph "Form Fields"
        ItemName["Item Name Field"]
        Description["Description Field"]
        Quantity["Quantity Field"]
        Price["Price Field"]
        Total["Total Field (Calculated)"]
    end
    
    ItemRow --> ItemName
    ItemRow --> Description
    ItemRow --> Quantity
    ItemRow --> Price
    ItemRow --> Total
    
    Quantity -- "onChange" --> updateQt["Update Quantity"]
    Price -- "onChange" --> updatePrice["Update Price"]
    
    updateQt --> calculateTotal["Calculate Total"]
    updatePrice --> calculateTotal
    calculateTotal --> Total
```

Sources:
- [frontend/src/modules/ErpPanelModule/ItemRow.jsx]()

### DeleteItem Component

The `DeleteItem` component is a modal dialog that confirms before deleting an ERP entity.

Key features:
- Displays a confirmation message with entity details
- Handles the deletion process
- Shows loading state during deletion
- Refreshes the entity list after successful deletion

Sources:
- [frontend/src/modules/ErpPanelModule/DeleteItem.jsx]()

## Layout Components

### ErpLayout

The `ErpLayout` component provides the basic layout structure for ERP-related pages. It wraps content in the `ErpContextProvider` to provide access to ERP-specific state and actions.

Key features:
- Sets up the basic layout structure
- Provides consistent styling and spacing
- Wraps content in the ErpContextProvider

```jsx
<ErpContextProvider>
  <Content
    className="whiteBox shadow layoutPadding"
    style={{
      margin: '30px auto',
      width: '100%',
      maxWidth: '1100px',
      minHeight: '600px',
    }}
  >
    {children}
  </Content>
</ErpContextProvider>
```

Sources:
- [frontend/src/layout/ErpLayout/index.jsx]()

### CrudLayout

The `CrudLayout` component extends the basic layout with a sidebar panel for CRUD operations.

Key features:
- Combines DefaultLayout with SidePanel
- Manages panel state (open/closed)
- Provides a consistent layout for CRUD operations

```mermaid
flowchart TD
    CrudLayout["CrudLayout"]
    DefaultLayout["DefaultLayout"]
    SidePanel["SidePanel"]
    ContentBox["ContentBox"]
    
    CrudLayout --> DefaultLayout
    DefaultLayout --> SidePanel
    DefaultLayout --> ContentBox
    
    SidePanel --> TopContent["topContent (Form)"]
    SidePanel --> BottomContent["bottomContent (Buttons)"]
    SidePanel --> FixHeaderPanel["fixHeaderPanel"]
    
    ContentBox --> Children["Main Content"]
```

Sources:
- [frontend/src/layout/CrudLayout/index.jsx]()

### SidePanel Component

The `SidePanel` component is a collapsible drawer that contains forms and actions for creating and updating ERP entities.

Key features:
- Renders as a drawer on the right side of the screen
- Can be collapsed/expanded
- Contains a CollapseBox component for forms
- Has separate sections for top and bottom content

```mermaid
flowchart TD
    SidePanel["SidePanel Component"]
    Drawer["Ant Design Drawer"]
    CollapseBox["CollapseBox Component"]
    
    SidePanel --> Drawer
    Drawer --> SidePanelContent["SidePanel Content"]
    SidePanelContent --> FixHeaderPanel["Fixed Header Panel"]
    SidePanelContent --> CollapseBox
    
    CollapseBox --> TopContent["Top Content (Form)"]
    CollapseBox --> BottomContent["Bottom Content (Actions)"]
```

Sources:
- [frontend/src/components/SidePanel/index.jsx]()

## Form Integration Components

### CreateForm Component

The `CreateForm` component is a wrapper for entity creation forms. It handles form submission, validation, and Redux integration.

Key features:
- Wraps entity-specific form elements
- Handles form submission to Redux
- Manages success/error states
- Resets form after successful submission

Sources:
- [frontend/src/components/CreateForm/index.jsx]()

### UpdateForm Component

The `UpdateForm` component is similar to CreateForm but designed for updating existing entities.

Key features:
- Populates form with current entity data
- Handles form submission for updates
- Manages date conversion for date fields
- Provides cancel and save buttons

Sources:
- [frontend/src/components/UpdateForm/index.jsx]()

## Data Flow and State Management

The ERP Panel Components interact with the Redux store and context providers to manage state and perform CRUD operations. The following diagram illustrates the data flow through these components:

```mermaid
sequenceDiagram
    participant User
    participant Component as ERP Panel Component
    participant Context as ERP/CRUD Context
    participant Action as Redux Action
    participant API as API Request
    participant Store as Redux Store
    
    User->>Component: Interacts (fill form, click submit)
    Component->>Action: Dispatches action
    Action->>API: Makes API request
    API-->>Action: Returns response
    Action->>Store: Updates state
    Store-->>Component: Receives updated state
    Component->>Context: Updates context state
    Context-->>Component: Provides UI state (panel open/closed)
    Component->>User: Updates UI
```

The state management in ERP Panel Components involves two main aspects:

1. **Entity Data State**: Managed through Redux with actions for creating, reading, updating, and deleting entities.
2. **UI State**: Managed through Context providers (ErpContext and CrudContext) for controlling panel visibility, form collapse state, and other UI-related states.

Sources:
- [frontend/src/modules/ErpPanelModule/CreateItem.jsx:40-104]()
- [frontend/src/modules/ErpPanelModule/DeleteItem.jsx:10-44]()
- [frontend/src/components/CreateForm/index.jsx:21-44]()
- [frontend/src/components/UpdateForm/index.jsx:31-92]()

## Configuration and Customization

ERP Panel Components are designed to be configurable and reusable across different entity types. Configuration is passed through the `config` prop, which typically includes:

| Configuration Key | Description | Example |
|-------------------|-------------|---------|
| `entity` | The entity type (e.g., 'invoice', 'quote') | `'invoice'` |
| `PANEL_TITLE` | The title displayed in the side panel | `'Invoice'` |
| `DATATABLE_TITLE` | The title for the data table | `'Invoice List'` |
| `ADD_NEW_ENTITY` | Text for the "Add New" button | `'Add New Invoice'` |
| `ENTITY_NAME` | Display name for the entity | `'Invoice'` |
| `deleteModalLabels` | Fields to display in delete confirmation | `['number', 'client.name']` |

Example configuration from Invoice page:

```jsx
const configPage = {
  entity: 'invoice',
  PANEL_TITLE: translate('invoice'),
  DATATABLE_TITLE: translate('invoice_list'),
  ADD_NEW_ENTITY: translate('add_new_invoice'),
  ENTITY_NAME: translate('invoice'),
  RECORD_ENTITY: translate('record_payment'),
};
```

Sources:
- [frontend/src/pages/Invoice/InvoiceCreate.jsx:4-20]()
- [frontend/src/pages/Invoice/InvoiceRead.jsx:4-20]()
- [frontend/src/pages/Invoice/InvoiceUpdate.jsx:4-20]()

## Integration Examples

Below is an example of how the ERP Panel Components are integrated into the Invoice module:

### Invoice Creation Flow

1. User navigates to the Invoice Create page
2. `InvoiceCreate` component renders with the appropriate configuration
3. `CreateInvoiceModule` uses the `CreateItem` component with a custom form
4. User fills out the invoice form, including line items (using `ItemRow` components)
5. On submit, `CreateItem` processes the data (calculating totals) and dispatches a Redux action
6. Upon successful creation, the user is redirected to the invoice detail page

```mermaid
flowchart TD
    InvoiceCreatePage["InvoiceCreate Page"]
    CreateInvoiceModule["CreateInvoiceModule"]
    CreateItem["CreateItem Component"]
    InvoiceForm["Invoice-specific Form"]
    ItemRow["ItemRow Components"]
    ReduxAction["erp.create Action"]
    API["API Call"]
    Redirect["Redirect to Detail View"]
    
    InvoiceCreatePage --> CreateInvoiceModule
    CreateInvoiceModule --> CreateItem
    CreateItem --> InvoiceForm
    InvoiceForm --> ItemRow
    
    CreateItem -- "Form Submit" --> CalculateTotals["Calculate Totals"]
    CalculateTotals --> ReduxAction
    ReduxAction --> API
    API -- "Success" --> Redirect
```

Sources:
- [frontend/src/pages/Invoice/InvoiceCreate.jsx]()
- [frontend/src/modules/ErpPanelModule/CreateItem.jsx:89-104]()
- [frontend/src/modules/ErpPanelModule/ItemRow.jsx]()

## Security Considerations

When implementing or extending ERP Panel Components, consider the following security aspects:

1. **Input Validation**: All form inputs should be validated both on the client and server side.
2. **Authentication and Authorization**: Ensure that CRUD operations are only performed by authorized users.
3. **CSRF Protection**: Implement protection against Cross-Site Request Forgery.
4. **Data Sanitization**: Sanitize input data to prevent XSS attacks.

Refer to the project's security policy for more details on security best practices.

Sources:
- [SECURITY.md]()

## Conclusion

The ERP Panel Components form a cohesive system for managing ERP entities in the IDURAR ERP/CRM application. They provide a consistent user interface while allowing for entity-specific customization. Understanding these components is essential for extending the system with new entity types or customizing the behavior of existing ones.

---

# Page: Profile and Admin Components

# Profile and Admin Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/forms/AdminForm.jsx](frontend/src/forms/AdminForm.jsx)
- [frontend/src/forms/CustomerForm.jsx](frontend/src/forms/CustomerForm.jsx)
- [frontend/src/forms/EmployeeForm.jsx](frontend/src/forms/EmployeeForm.jsx)
- [frontend/src/modules/ProfileModule/components/AdminInfo.jsx](frontend/src/modules/ProfileModule/components/AdminInfo.jsx)
- [frontend/src/modules/ProfileModule/components/Profile.jsx](frontend/src/modules/ProfileModule/components/Profile.jsx)
- [frontend/src/modules/ProfileModule/components/UpdateAdmin.jsx](frontend/src/modules/ProfileModule/components/UpdateAdmin.jsx)
- [frontend/src/modules/ProfileModule/index.jsx](frontend/src/modules/ProfileModule/index.jsx)
- [frontend/src/redux/auth/selectors.js](frontend/src/redux/auth/selectors.js)
- [frontend/src/redux/settings/index.js](frontend/src/redux/settings/index.js)

</details>



## Purpose and Scope

This document provides a technical overview of the Profile and Admin Components in the IDURAR ERP/CRM system. These components enable users to view and manage their profile information, update personal details, and change passwords. The documentation covers the component architecture, data flow, and the relationship between the various UI elements that make up the profile management system.

For information about broader UI component systems, see [UI Components](#5).

Sources: [frontend/src/modules/ProfileModule/index.jsx]()

## Component Architecture

The Profile and Admin Components are organized in a hierarchical structure, with the ProfileModule serving as the entry point. Let's examine this architecture:

```mermaid
graph TD
    subgraph "ProfileModule"
        PM["ProfileModule"] --> PL["ProfileLayout"]
        PL --> PC["Profile Component"]
        PC --> AI["AdminInfo"]
        PC --> UA["UpdateAdmin"]
        PC --> PM2["PasswordModal"]
    end

    subgraph "Forms"
        UA --> PAF["ProfileAdminForm"]
        PAF --> AF["AdminForm"]
    end

    subgraph "Redux State"
        AI -- "reads" --> RS["Redux Store"]
        UA -- "dispatches\nupdateProfile" --> RS
        RS -- "selectCurrentAdmin" --> AI
        RS -- "selectCurrentAdmin" --> UA
    end

    style ProfileModule fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Forms fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Redux fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [frontend/src/modules/ProfileModule/index.jsx]()
- [frontend/src/modules/ProfileModule/components/Profile.jsx]()
- [frontend/src/modules/ProfileModule/components/AdminInfo.jsx]()
- [frontend/src/modules/ProfileModule/components/UpdateAdmin.jsx]()

## Profile Module Structure

The ProfileModule is the entry point for the profile management functionality, providing the layout and rendering the Profile component within the appropriate container.

```mermaid
classDiagram
    class ProfileModule {
        +render()
    }
    
    class ProfileLayout {
        +children
    }
    
    class Profile {
        +config
        +state
        +read.isOpen
        +update.isOpen
    }
    
    class AdminInfo {
        +config
        +profileContextAction
        +currentAdmin
    }
    
    class UpdateAdmin {
        +config
        +form
        +handleSubmit()
        +onSubmit()
    }
    
    class PasswordModal {
        +visible
        +onCancel()
        +onSubmit()
    }
    
    ProfileModule --> ProfileLayout: uses
    ProfileLayout --> Profile: renders
    Profile --> AdminInfo: renders when read.isOpen
    Profile --> UpdateAdmin: renders when update.isOpen
    Profile --> PasswordModal: always renders
```

Sources:
- [frontend/src/modules/ProfileModule/index.jsx]()
- [frontend/src/modules/ProfileModule/components/Profile.jsx]()

## Profile Context and State Management

The Profile component uses a context provider pattern to manage state and actions. The context provides visibility control for different views through a state object with `read` and `update` properties.

```mermaid
graph TD
    PC["ProfileContext"] -- "provides" --> S["State"]
    PC -- "provides" --> A["Actions"]
    
    S --> RO["read.isOpen"]
    S --> UO["update.isOpen"]
    
    A --> MP["modal.open()"]
    A --> MC["modal.close()"]
    A --> UP["updatePanel.open()"]
    A --> UC["updatePanel.close()"]
    
    subgraph "Components using context"
        P["Profile"] -- "consumes" --> PC
        AI["AdminInfo"] -- "consumes" --> PC
        UA["UpdateAdmin"] -- "consumes" --> PC
    end
```

Sources:
- [frontend/src/modules/ProfileModule/components/Profile.jsx]()
- [frontend/src/modules/ProfileModule/components/AdminInfo.jsx]()
- [frontend/src/modules/ProfileModule/components/UpdateAdmin.jsx]()

## Admin Information Display

The AdminInfo component displays the current admin's information and provides actions for editing the profile and updating the password.

### Key Features
- Displays admin's photo with fallback to first letter avatar
- Shows admin details: name, surname, email, role
- Provides buttons for editing profile and updating password
- Contains a logout button

### Data Flow

```mermaid
sequenceDiagram
    participant AI as AdminInfo
    participant PC as ProfileContext
    participant RS as Redux Store
    participant Nav as Navigation
    
    AI->>RS: selectCurrentAdmin
    RS-->>AI: returns current admin data
    
    AI->>PC: updatePanel.open()
    PC-->>AI: updates context state
    
    AI->>PC: modal.open()
    PC-->>AI: updates context state
    
    AI->>Nav: navigate('/logout')
```

Sources:
- [frontend/src/modules/ProfileModule/components/AdminInfo.jsx]()
- [frontend/src/redux/auth/selectors.js]()

## Admin Profile Update

The UpdateAdmin component provides a form interface for updating admin profile information.

### Update Process Flow

```mermaid
sequenceDiagram
    participant UA as UpdateAdmin
    participant F as Form
    participant RS as Redux Store
    participant PC as ProfileContext
    
    UA->>RS: selectCurrentAdmin
    RS-->>UA: returns current admin data
    
    UA->>F: setFieldsValue(currentAdmin)
    
    Note over UA,F: User makes changes
    
    UA->>F: form.submit()
    F-->>UA: onSubmit(formValues)
    
    UA->>RS: dispatch(updateProfile({entity, jsonData}))
    UA->>PC: updatePanel.close()
```

Sources:
- [frontend/src/modules/ProfileModule/components/UpdateAdmin.jsx]()

## Form Components

The system includes several form components for managing different user types. Each form provides specific fields and validation rules appropriate for the entity type.

### Admin Form Structure

The AdminForm component provides fields for admin user information with validation:

| Field | Type | Validation | Purpose |
|-------|------|------------|---------|
| name | Input | Required | Admin's first name |
| surname | Input | Required | Admin's last name |
| email | Input | Required, Email | Admin's email address |
| password | Input.Password | Required (only for new admins) | Admin's password |
| role | Select | Required | Admin's role in the system |
| enabled | Switch | - | Admin account status |

Sources:
- [frontend/src/forms/AdminForm.jsx]()

### Employee Form Structure

The EmployeeForm provides fields for employee information:

| Field | Type | Validation | Purpose |
|-------|------|------------|---------|
| name | Input | Required | Employee's first name |
| surname | Input | Required | Employee's last name |
| birthday | DatePicker | Required | Employee's date of birth |
| birthplace | Input | Required | Employee's place of birth |
| gender | Select | Required | Employee's gender |
| email | Input | Required, Email | Employee's email address |
| phone | Input | Required, Pattern | Employee's phone number |
| department | Input | Required | Employee's department |
| position | Input | Required | Employee's position |
| address | Input | Required | Employee's address |
| state | Input | Required | Employee's state |

Sources:
- [frontend/src/forms/EmployeeForm.jsx]()

## Role-Based Access and Permissions

The AdminForm includes a role selection that determines the user's access level in the system:

```mermaid
graph TD
    R["Role Selection"] --> O["owner"]
    R --> A["admin"]
    R --> M["manager"]
    R --> E["employee"]
    R --> C["create_only"]
    R --> RO["read_only"]
    
    O -- "Highest privileges" --> FS["Full System Access"]
    A -- "Admin privileges" --> FS
    M -- "Management privileges" --> LFS["Limited Full Access"]
    E -- "Employee privileges" --> BA["Basic Access"]
    C -- "Creation privileges" --> CRA["Create Record Access"]
    RO -- "View privileges" --> VRA["View Record Access"]
```

The form applies different restrictions based on the `isForAdminOwner` prop, which determines if certain roles can be selected.

Sources:
- [frontend/src/forms/AdminForm.jsx:75-101]()

## Redux Integration

The Profile components integrate with Redux for state management, using selectors to access current admin information and dispatching actions to update the profile.

### Key Redux Elements

- `selectCurrentAdmin` selector: Retrieves the current admin data from the auth state
- `updateProfile` action: Updates the admin profile in the backend and Redux store

Sources:
- [frontend/src/redux/auth/selectors.js]()
- [frontend/src/modules/ProfileModule/components/UpdateAdmin.jsx:40]()

## Internationalization Support

All UI text in the Profile and Admin components is internationalized using the `useLanguage` hook, which allows the application to display content in multiple languages.

Sources:
- [frontend/src/forms/AdminForm.jsx:6]()
- [frontend/src/modules/ProfileModule/components/AdminInfo.jsx:13]()
- [frontend/src/modules/ProfileModule/components/UpdateAdmin.jsx:14]()

## Security Features

The Profile and Admin components include several security features:

1. Password updating through a modal dialog
2. Form validation to ensure data integrity
3. Role-based access control for admin management
4. Secure password handling (no displaying of existing passwords)
5. Account disabling functionality (enabled switch)

Sources:
- [frontend/src/forms/AdminForm.jsx:60-72]()
- [frontend/src/forms/AdminForm.jsx:105-112]()
- [frontend/src/modules/ProfileModule/components/AdminInfo.jsx:41-49]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/.env](backend/.env)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [backend/src/public/uploads/setting/company-logo.png](backend/src/public/uploads/setting/company-logo.png)
- [backend/src/utils/currency.js](backend/src/utils/currency.js)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [image.png](image.png)

</details>



This guide provides developers with comprehensive instructions for extending, customizing, and deploying the IDURAR ERP/CRM system. It serves as a reference for understanding the codebase architecture and implementing new features.

For information about specific features of the ERP/CRM modules, see [ERP Core Modules](#4). For details on the frontend UI components, see [UI Components](#5).

## Development Environment Setup

Before you begin development on IDURAR, you'll need to set up your local environment properly.

### Prerequisites

- Node.js version 20.9.0 (as specified in package.json)
- npm version 10.2.4
- MongoDB
- Git

### Installation Steps

Follow these steps to set up your development environment:

1. Clone the repository
```bash
git clone https://github.com/idurar/idurar-erp-crm.git
cd idurar-erp-crm
```

2. Create your MongoDB database (local or cloud-based)

3. Configure backend environment variables by editing the `.env` file in the backend directory:
```
DATABASE="your-mongodb-uri"
JWT_SECRET="your_private_jwt_secret_key"
NODE_ENV="development"
```

4. Install backend dependencies and run setup script:
```bash
cd backend
npm install
npm run setup
```

5. Install frontend dependencies:
```bash
cd frontend
npm install
```

6. Start development servers:
   - Backend: `npm run dev` (from backend directory)
   - Frontend: `npm run dev` (from frontend directory)

### Project Structure

```
idurar-erp-crm/
├── backend/
│   ├── src/
│   │   ├── controllers/     # API controllers
│   │   ├── models/          # Mongoose models
│   │   ├── routes/          # API routes
│   │   ├── middleware/      # Middleware functions
│   │   ├── setup/           # Setup scripts
│   │   ├── utils/           # Utility functions
│   │   ├── public/          # Static files
│   │   ├── app.js           # Express application
│   │   └── server.js        # Server entry point
│   └── package.json        
└── frontend/
    ├── src/
    │   ├── apps/            # Application entry points
    │   ├── components/      # Reusable components
    │   ├── context/         # React contexts
    │   ├── forms/           # Form components
    │   ├── layout/          # Layout components
    │   ├── locale/          # Internationalization
    │   ├── modules/         # Feature modules
    │   ├── redux/           # State management
    │   ├── request/         # API client
    │   ├── router/          # Routing configuration
    │   └── main.jsx         # Entry point
    └── package.json
```

Sources: [frontend/package.json](), [backend/package.json](), [INSTALLATION-INSTRUCTIONS.md]()

## System Architecture

### High-Level Architecture Overview

The diagram below illustrates the high-level architecture of the IDURAR ERP/CRM system:

```mermaid
graph TD
    Client["Client Browser"] --> Frontend["React Frontend"]
    Frontend --> APIClient["API Client Layer"]
    APIClient --> Backend["Express Backend"]
    Backend --> Database["MongoDB Database"]
    
    subgraph "Frontend Components"
        Frontend --> ReactComponents["React Components"]
        Frontend --> ReduxStore["Redux Store"]
        Frontend --> AntDesign["Ant Design Components"]
        Frontend --> I18n["Internationalization"]
    end
    
    subgraph "Backend Components"
        Backend --> Controllers["API Controllers"]
        Backend --> Models["Mongoose Models"]
        Backend --> Middleware["Express Middleware"]
        Backend --> PDFGenerator["PDF Generation"]
    end
```

Sources: [frontend/package.json](), [backend/package.json](), [frontend/src/apps/IdurarOs.jsx]()

### Frontend Architecture

The following diagram shows the frontend architecture, highlighting the main components and their relationships:

```mermaid
graph TD
    EntryPoint["main.jsx"] --> RootApp["RootApp.jsx"]
    RootApp --> IdurarOs["IdurarOs.jsx"]
    IdurarOs --> AuthRouter["AuthRouter"] 
    IdurarOs --> ErpApp["ErpApp"]
    
    subgraph "Routing System"
        AppRouter["AppRouter"] --> PrivateRoute["PrivateRoute"]
        PrivateRoute --> ERPModules["ERP Modules"]
        AuthRouter --> PublicRoute["PublicRoute"] 
        PublicRoute --> AuthForms["Authentication Forms"]
    end
    
    subgraph "State Management"
        ReduxStore["Redux Store"] 
        Actions["Actions"] --> ReduxStore
        ReduxStore --> Reducers["Reducers"]
        Components["UI Components"] --> Actions
        ReduxStore --> Components
    end
    
    subgraph "API Communication"
        APIClient["request.js"] --> ErrorHandler["errorHandler.js"]
        Actions --> APIClient
    end
    
    subgraph "Modules"
        ERPModules --> InvoiceModule["Invoice Module"]
        ERPModules --> QuoteModule["Quote Module"]
        ERPModules --> PaymentModule["Payment Module"]
        ERPModules --> ClientModule["Client Module"]
        ERPModules --> SettingsModule["Settings Module"]
    end
```

Sources: [frontend/src/apps/IdurarOs.jsx](), [frontend/package.json]()

### Backend Architecture

This diagram illustrates the backend architecture, focusing on the API routes, controllers, and models:

```mermaid
graph TD
    EntryPoint["server.js"] --> App["app.js"]
    App --> Routes["Express Routes"]
    Routes --> Controllers["API Controllers"]
    Controllers --> Models["Mongoose Models"]
    Models --> MongoDB["MongoDB"]
    
    subgraph "Routes"
        Routes --> CoreRoutes["Core Routes"]
        Routes --> ERPRoutes["ERP Routes"]
        Routes --> AuthRoutes["Auth Routes"]
        Routes --> DownloadRoutes["Download Routes"]
    end
    
    subgraph "Controllers"
        Controllers --> AuthController["Auth Controller"]
        Controllers --> InvoiceController["Invoice Controller"]
        Controllers --> QuoteController["Quote Controller"]
        Controllers --> PaymentController["Payment Controller"]
        Controllers --> ClientController["Client Controller"]
        Controllers --> AdminController["Admin Controller"]
    end
    
    subgraph "Models"
        Models --> AdminModel["Admin Model"]
        Models --> InvoiceModel["Invoice Model"]
        Models --> QuoteModel["Quote Model"]
        Models --> PaymentModel["Payment Model"]
        Models --> ClientModel["Client Model"]
        Models --> SettingModel["Setting Model"]
    end
    
    App --> Middleware["Middleware"]
    Middleware --> AuthMiddleware["Auth Middleware"]
    Middleware --> UploadMiddleware["Upload Middleware"]
    Middleware --> ErrorHandler["Error Handler"]
```

Sources: [backend/package.json](), [backend/.env]()

## Extending the System

### Adding New Features

This section explains how to extend the IDURAR system by adding new modules, API endpoints, and UI components.

#### Adding a New ERP Module

To add a new module (e.g., "Suppliers"), follow these steps:

1. **Backend Implementation**:
   - Create a new model in `backend/src/models/`
   - Create a new controller in `backend/src/controllers/`
   - Add new routes in `backend/src/routes/`

2. **Frontend Implementation**:
   - Create a new module directory in `frontend/src/modules/`
   - Implement list, create, update, and view components
   - Create Redux actions, reducers, and selectors
   - Update navigation menu

Here's a detailed implementation flow diagram:

```mermaid
graph TD
    Start["New Module Implementation"] --> BackendModel["1. Create Backend Model"]
    BackendModel --> BackendController["2. Create Backend Controller"]
    BackendController --> BackendRoutes["3. Define API Routes"]
    BackendRoutes --> FrontendRedux["4. Create Redux Files"]
    FrontendRedux --> FrontendComponents["5. Create UI Components"]
    FrontendComponents --> Navigation["6. Update Navigation"]
    Navigation --> End["Complete Module"]
    
    subgraph "Backend Steps"
        BackendModel
        BackendController
        BackendRoutes
    end
    
    subgraph "Frontend Steps"
        FrontendRedux
        FrontendComponents
        Navigation
    end
```

##### Backend Model Example

For a new supplier module, create a model with fields like:

```javascript
// Path: backend/src/models/SupplierModel.js
const mongoose = require('mongoose');

const supplierSchema = new mongoose.Schema({
  company: { type: String, required: true },
  contact: { type: String, required: true },
  email: { type: String, required: true },
  phone: { type: String },
  address: { type: String },
  // Other fields...
  created: { type: Date, default: Date.now },
  updated: { type: Date, default: Date.now },
});

module.exports = mongoose.model('Supplier', supplierSchema);
```

##### Backend Controller Example

Create a controller with CRUD operations:

```javascript
// Path: backend/src/controllers/supplierController.js
const Supplier = require('../models/SupplierModel');

// Create controller methods
exports.create = async (req, res) => {
  // Implementation...
};

exports.read = async (req, res) => {
  // Implementation...
};

// Other methods...
```

##### API Routes Example

Add routes to expose the API:

```javascript
// Path: backend/src/routes/api/supplierRoutes.js
const express = require('express');
const router = express.Router();
const supplierController = require('../../controllers/supplierController');

router.post('/', supplierController.create);
router.get('/:id', supplierController.read);
// Other routes...

module.exports = router;
```

##### Frontend Redux Implementation

Create actions, reducers, and selectors for state management.

#### Adding API Endpoints

To add new API endpoints to existing modules:

1. Add a new method to the relevant controller
2. Define a new route in the corresponding router file
3. Implement input validation using Joi
4. Add appropriate error handling
5. Update or add new Redux actions in the frontend

#### Adding UI Components

When adding new UI components:

1. Create the component in `frontend/src/components/` or the appropriate module directory
2. Use Ant Design (AntD) components for UI consistency
3. Add internationalization support using the i18n system
4. Connect the component to Redux state if needed
5. Implement proper validation and error handling

### Customization

#### Customizing Forms

To customize existing forms:

1. Locate the form component in the frontend code
2. Modify the form fields as needed
3. Update validation rules
4. If adding new fields, ensure the backend model and controller are updated accordingly

#### Customizing the UI

To customize the look and feel:

1. Modify the layout components in `frontend/src/layout/`
2. Customize Ant Design themes
3. Change CSS/styling

#### Adding Custom Logic

For custom business logic:

1. Implement the logic in the appropriate controller
2. Create utility functions in `backend/src/utils/` if needed
3. Update frontend components and Redux actions to support the new logic

## Deployment

### Production Build

To build the application for production:

1. **Frontend**:
```bash
cd frontend
npm run build
```
This creates optimized production files in the `dist` directory.

2. **Backend**:
```bash
cd backend
npm run production
```
This runs the server in production mode.

### Environment Configuration

For production deployment, ensure these environment variables are set:

```
DATABASE=<mongodb-connection-uri>
JWT_SECRET=<secure-jwt-secret>
NODE_ENV=production
PUBLIC_SERVER_FILE=<public-server-url>
```

You may add additional variables for email service, file storage, etc.

### Deployment Options

IDURAR can be deployed using various methods:

1. **Traditional Hosting**:
   - Deploy the built frontend to a static hosting service
   - Deploy the backend to a Node.js hosting service
   - Set up a MongoDB database

2. **Docker**:
   - Use the provided Docker configuration for containerized deployment
   - Configure environment variables through Docker

3. **Cloud Platforms**:
   - DigitalOcean (an official sponsor)
   - AWS, Google Cloud, or Azure
   - Heroku or similar PaaS providers

A typical production deployment architecture:

```mermaid
graph TD
    Client["User Browser"] --> CDN["CDN"]
    CDN --> StaticHosting["Static Hosting (Frontend)"]
    Client --> APIServer["API Server (Backend)"]
    APIServer --> Database["MongoDB Database"]
    APIServer --> FileStorage["File Storage"]
    APIServer --> EmailService["Email Service"]
    
    subgraph "Server Environment"
        APIServer
        Database
        FileStorage
        EmailService
    end
```

Sources: [README.md](), [backend/package.json](), [frontend/package.json](), [backend/.env]()

## Best Practices

### Code Organization

- Follow the established module pattern
- Keep components small and focused
- Use descriptive naming for functions and variables
- Document complex logic with comments

### Performance Considerations

- Use React.memo for components that render frequently
- Implement pagination for large data sets
- Use indexes in MongoDB for frequently queried fields
- Optimize API calls and state updates

### Security Best Practices

- Always validate input on both frontend and backend
- Never expose sensitive information in client-side code
- Use proper authentication middleware for protected routes
- Keep JWT secrets secure and use strong secrets in production
- Sanitize user inputs to prevent injection attacks

### Contribution Guidelines

When contributing to the project:

1. Follow the established code style
2. Write tests for new features
3. Document your changes
4. Submit pull requests with clear descriptions

Sources: [README.md](), [CONTRIBUTING.md]()

## Troubleshooting

### Common Issues

1. **OpenSSL Errors**: 
   If you encounter OpenSSL issues with Node.js v17+, set the environment variable:
   ```
   export NODE_OPTIONS=--openssl-legacy-provider
   ```

2. **MongoDB Connection Issues**:
   - Verify your MongoDB URI
   - Ensure your IP is whitelisted in MongoDB Atlas
   - Check for valid database credentials

3. **Build Errors**:
   - Clear node_modules and reinstall dependencies
   - Ensure you're using the specified Node.js and npm versions

Sources: [INSTALLATION-INSTRUCTIONS.md]()

---

# Page: Adding New Features

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/AutoCompleteAsync/index.jsx](frontend/src/components/AutoCompleteAsync/index.jsx)
- [frontend/src/components/CreateForm/index.jsx](frontend/src/components/CreateForm/index.jsx)
- [frontend/src/components/CrudModal/index.jsx](frontend/src/components/CrudModal/index.jsx)
- [frontend/src/components/DeleteModal/index.jsx](frontend/src/components/DeleteModal/index.jsx)
- [frontend/src/components/SearchItem/index.jsx](frontend/src/components/SearchItem/index.jsx)
- [frontend/src/components/SidePanel/index.jsx](frontend/src/components/SidePanel/index.jsx)
- [frontend/src/components/UpdateForm/index.jsx](frontend/src/components/UpdateForm/index.jsx)
- [frontend/src/layout/CrudLayout/index.jsx](frontend/src/layout/CrudLayout/index.jsx)
- [frontend/src/layout/ErpLayout/index.jsx](frontend/src/layout/ErpLayout/index.jsx)
- [frontend/src/modules/ErpPanelModule/CreateItem.jsx](frontend/src/modules/ErpPanelModule/CreateItem.jsx)
- [frontend/src/modules/ErpPanelModule/DeleteItem.jsx](frontend/src/modules/ErpPanelModule/DeleteItem.jsx)
- [frontend/src/modules/ErpPanelModule/ItemRow.jsx](frontend/src/modules/ErpPanelModule/ItemRow.jsx)
- [frontend/src/modules/ProfileModule/components/PasswordModal.jsx](frontend/src/modules/ProfileModule/components/PasswordModal.jsx)
- [frontend/src/redux/crud/actions.js](frontend/src/redux/crud/actions.js)
- [frontend/src/redux/erp/actions.js](frontend/src/redux/erp/actions.js)
- [frontend/src/utils/helpers.js](frontend/src/utils/helpers.js)

</details>



This guide provides a comprehensive workflow for developing and integrating new features into the IDURAR ERP/CRM system. It covers both backend and frontend implementation patterns, focusing on the standard architectural approaches used throughout the codebase.

For information about customizing existing features, see [Customization](#6.2). For deployment instructions after adding features, see [Deployment](#6.3).

## Feature Development Overview

The IDURAR ERP/CRM system follows a consistent architecture pattern that makes adding new features straightforward once you understand the basic workflow. New features typically follow this implementation path:

```mermaid
flowchart TD
    A["Plan Feature Requirements"] --> B["Create Backend Components"]
    B --> C["Implement Frontend Redux Integration"]
    C --> D["Develop UI Components"]
    D --> E["Add to Navigation"]
    E --> F["Test and Deploy"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The system is designed around entity-based modules (such as Invoice, Quote, Payment) that share common patterns for CRUD operations and UI presentation.

Sources: [frontend/src/redux/erp/actions.js:4-299](), [frontend/src/modules/ErpPanelModule/CreateItem.jsx:40-139]()

## Backend Implementation

While this guide focuses on frontend implementation, it's important to understand that new features require corresponding backend components. The typical backend structure includes:

```mermaid
flowchart TD
    A["Create Mongoose Model"] --> B["Implement API Controllers"]
    B --> C["Define API Routes"]
    C --> D["Add Validation Middleware"]
    
    subgraph "Model Definition"
        M1["Define Schema"]
        M2["Add Validation"]
        M3["Create Methods"]
    end
    
    subgraph "Controller Implementation"
        C1["CRUD Operations"]
        C2["Business Logic"]
        C3["Response Formatting"]
    end
    
    A --> M1 --> M2 --> M3
    B --> C1 --> C2 --> C3
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

After implementing the backend components, you can proceed with the frontend implementation, which is the focus of this guide.

## Frontend Implementation

### 1. Redux Integration

New features need to be integrated with the Redux state management system to handle CRUD operations and maintain application state.

#### Using Existing Redux Actions

The system provides standardized Redux actions for CRUD operations in the `erp` object from [frontend/src/redux/erp/actions.js]().

```mermaid
flowchart TD
    subgraph "Redux Actions"
        list["erp.list()"]
        create["erp.create()"]
        read["erp.read()"]
        update["erp.update()"]
        delete["erp.delete()"]
        search["erp.search()"]
    end
    
    subgraph "Feature Components"
        listComp["List Component"]
        createComp["Create Component"]
        readComp["Read Component"]
        updateComp["Update Component"]
    end
    
    listComp --> list
    createComp --> create
    readComp --> read
    updateComp --> update
    
    list --> redux[(Redux Store)]
    create --> redux
    read --> redux
    update --> redux
    delete --> redux
    search --> redux
    
    redux --> Components{UI Components}
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The main Redux actions you'll use for your new feature include:

1. `erp.list()`: Fetches a list of entities with pagination
2. `erp.create()`: Creates a new entity
3. `erp.read()`: Fetches a single entity by ID
4. `erp.update()`: Updates an entity
5. `erp.delete()`: Deletes an entity
6. `erp.search()`: Searches for entities

To use these actions, you'll need to:

1. Import the erp actions:
   ```javascript
   import { erp } from '@/redux/erp/actions';
   ```

2. Dispatch them using Redux's dispatch function:
   ```javascript
   dispatch(erp.create({ entity: 'yourEntity', jsonData: formData }));
   ```

Sources: [frontend/src/redux/erp/actions.js:4-299](), [frontend/src/modules/ErpPanelModule/CreateItem.jsx:11-14](), [frontend/src/modules/ErpPanelModule/CreateItem.jsx:103-104]()

### 2. Component Structure

New features should follow the established component structure:

```mermaid
flowchart TD
    subgraph "Feature Module"
        subgraph "Panel Components"
            CreateItem["CreateItem.jsx"]
            ReadItem["ReadItem.jsx"]
            UpdateItem["UpdateItem.jsx"]
            DeleteItem["DeleteItem.jsx"]
        end
        
        subgraph "Form Components"
            ItemRow["ItemRow.jsx"]
            CreateForm["CreateForm.jsx"]
            FormFields["FormFields"]
        end
        
        subgraph "Table Components"
            DataTable["DataTable"]
            TableColumns["Column Definitions"]
        end
    end
    
    CreateItem --> CreateForm
    CreateForm --> FormFields
    FormFields --> ItemRow
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [frontend/src/modules/ErpPanelModule/CreateItem.jsx:1-139](), [frontend/src/modules/ErpPanelModule/ItemRow.jsx:1-119](), [frontend/src/modules/ErpPanelModule/DeleteItem.jsx:1-60]()

### 3. Creating Forms

Forms are a crucial part of most features. The standard pattern is:

1. Define your form fields
2. Use the `CreateForm` component to handle form submission
3. Implement form validation
4. Connect to Redux actions

Here's how to implement a form for your new feature:

```mermaid
flowchart TD
    subgraph "Form Implementation Flow"
        F1["Define Form Fields"] --> F2["Create Form Component"]
        F2 --> F3["Add Field Validation"]
        F3 --> F4["Implement onChange Handlers"]
        F4 --> F5["Connect to Redux Actions"]
    end
    
    subgraph "Common Form Components"
        FC1["Form.Item"]
        FC2["ItemRow"]
        FC3["AutoCompleteAsync"]
        FC4["Input/Select/etc."]
    end
    
    F2 --> FC1 & FC2 & FC3 & FC4
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

For dynamic form elements like item rows in invoices, use the `ItemRow` component pattern shown in [frontend/src/modules/ErpPanelModule/ItemRow.jsx]().

For items that require autocompletion, use the `AutoCompleteAsync` component as shown in [frontend/src/components/AutoCompleteAsync/index.jsx]().

Sources: [frontend/src/modules/ErpPanelModule/CreateItem.jsx:133-135](), [frontend/src/modules/ErpPanelModule/ItemRow.jsx:1-119](), [frontend/src/components/AutoCompleteAsync/index.jsx:11-145](), [frontend/src/components/CreateForm/index.jsx:1-60]()

### 4. Layout Integration

New features need to be integrated with the application's layout system. IDURAR uses several layout components:

```mermaid
flowchart TD
    DefaultLayout["DefaultLayout"] --> ErpLayout["ErpLayout"]
    DefaultLayout --> CrudLayout["CrudLayout"]
    
    ErpLayout --> FeatureContent["Feature Content"]
    
    CrudLayout --> SidePanel["SidePanel"]
    CrudLayout --> ContentBox["ContentBox"]
    
    SidePanel --> CollapsedBox["CollapsedBox"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

For new ERP features, you'll typically use `ErpLayout` as shown in [frontend/src/layout/ErpLayout/index.jsx]().

For features that require a side panel (like most CRUD operations), use `CrudLayout` as shown in [frontend/src/layout/CrudLayout/index.jsx]().

Sources: [frontend/src/layout/ErpLayout/index.jsx:1-25](), [frontend/src/layout/CrudLayout/index.jsx:1-76](), [frontend/src/components/SidePanel/index.jsx:11-100]()

## Step-by-Step Implementation Guide

Let's walk through the process of adding a new feature to the IDURAR system:

### 1. Define Your Entity

Start by defining what your new entity represents (e.g., Products, Services, Employees).

### 2. Create Backend Components

Implement the necessary backend components (model, controllers, routes).

### 3. Create Feature Module Directory

Create a new directory for your feature in `frontend/src/modules`, following the naming convention `YourFeatureModule`.

### 4. Implement Redux Integration

Use the existing Redux actions for your feature:

```javascript
// Example: Listing your entities
dispatch(erp.list({ entity: 'yourEntity', options: { page: 1, items: 10 } }));

// Example: Creating a new entity
dispatch(erp.create({ entity: 'yourEntity', jsonData: formData }));
```

### 5. Create UI Components

#### Create Form Component

Create a form component for your feature:

```javascript
import React from 'react';
import { Form, Input } from 'antd';
import { useDispatch } from 'react-redux';
import { erp } from '@/redux/erp/actions';

export default function YourFeatureForm({ current = null }) {
  // Form implementation
  // Use erp actions for CRUD operations
}
```

#### Create Item Components

If your feature has complex form items (like invoice line items), create separate components for them.

#### Implement List View

Create a component to display a list of your entities.

### 6. Add Layout and Routing

Integrate your feature with the layout system and add routes for it.

## Using Advanced Components

### AutoCompleteAsync Component

For fields that require searching and selecting from existing records:

```javascript
<AutoCompleteAsync
  entity="client" // The entity to search
  displayLabels={['name', 'email']} // Fields to display
  searchFields={['name', 'email']} // Fields to search
  outputValue="_id" // Value to return
  onSelect={handleSelectClient}
/>
```

Sources: [frontend/src/components/AutoCompleteAsync/index.jsx:11-145]()

### SidePanel Component

For features that need a side panel for creating/editing:

```javascript
<SidePanel
  config={{
    title: 'Your Feature',
    entity: 'yourEntity',
  }}
  topContent={<YourFeatureCreateForm />}
  bottomContent={<YourFeatureDetails />}
/>
```

Sources: [frontend/src/components/SidePanel/index.jsx:11-100]()

## Best Practices

1. **Follow Existing Patterns**: The IDURAR codebase follows consistent patterns. Study existing features like Invoice or Payment to understand these patterns.

2. **Use Existing Components**: Whenever possible, use existing components rather than creating new ones.

3. **Redux Actions**: Use the standard `erp` actions for most CRUD operations.

4. **Form Validation**: Implement proper form validation to ensure data integrity.

5. **Responsive Design**: Ensure your components work well on different screen sizes.

6. **Internationalization**: Use the translation system for all user-facing text.

7. **Code Organization**: Keep your code organized following the existing structure.

## Debugging and Testing

When developing new features, use the Redux DevTools to monitor state changes and debug issues. Test your feature thoroughly to ensure it works as expected.

```mermaid
flowchart TD
    subgraph "Testing Process"
        T1["Unit Testing"] --> T2["Integration Testing"]
        T2 --> T3["UI Testing"]
        T3 --> T4["End-to-End Testing"]
    end
    
    subgraph "Debugging Tools"
        D1["Redux DevTools"]
        D2["React DevTools"]
        D3["Browser Console"]
    end
    
    T1 & T2 & T3 & T4 --> D1 & D2 & D3
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

## Conclusion

Adding new features to the IDURAR ERP/CRM system involves understanding and following the established patterns for backend and frontend development. By adhering to these patterns, you can ensure your new features integrate seamlessly with the existing system.

Remember that the system is designed to be modular and extensible, making it relatively straightforward to add new functionality once you understand the architecture.

---

# Page: Customization

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/.env](frontend/.env)
- [frontend/src/RootApp.jsx](frontend/src/RootApp.jsx)
- [frontend/src/forms/TaxForm.jsx](frontend/src/forms/TaxForm.jsx)
- [frontend/src/locale/antdLocale.js](frontend/src/locale/antdLocale.js)
- [frontend/src/locale/coreTranslation.js](frontend/src/locale/coreTranslation.js)
- [frontend/src/locale/translation/otherTranslation.js](frontend/src/locale/translation/otherTranslation.js)
- [frontend/src/locale/translation/translation.js](frontend/src/locale/translation/translation.js)
- [frontend/src/main.jsx](frontend/src/main.jsx)
- [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx](frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx)
- [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx](frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx)
- [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx](frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx)
- [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx](frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx)
- [frontend/src/pages/Taxes/index.jsx](frontend/src/pages/Taxes/index.jsx)
- [frontend/temp.env](frontend/temp.env)

</details>



This document provides a comprehensive guide on how to customize the IDURAR ERP/CRM system to meet specific business needs. It covers internationalization, form customization, settings configuration, and appearance customization. For information about adding entirely new features to the system, see [Adding New Features](#6.1).

## 1. Internationalization Customization

The IDURAR ERP/CRM system comes with built-in internationalization support that can be extended and customized.

### 1.1 Translation System Architecture

```mermaid
graph TD
    subgraph "Internationalization Core"
        A["coreTranslation.js"] --> B["translation.js"]
        C["antdLocale.js"] --> D["Ant Design Components"]
        B --> E["languages object"]
    end
    
    subgraph "Language Files"
        E --> F["en_us.js"]
        E --> G["otherTranslation.js"]
        E --> H["custom language files"]
    end
    
    subgraph "Usage in Components"
        I["useLanguage hook"] --> E
        J["React Components"] --> I
    end
```

Sources: [frontend/src/locale/antdLocale.js](), [frontend/src/locale/translation/translation.js](), [frontend/src/locale/coreTranslation.js](), [frontend/src/locale/translation/otherTranslation.js]()

### 1.2 Adding a New Language

To add a new language to the system:

1. Create a new language file in `frontend/src/locale/translation/` directory (e.g., `fr_fr.js`)
2. Import and add the language to the `languages` object in `translation.js`
3. Update the `coreTranslation.js` file to include the new language code

```javascript
// Example of adding French language support
// 1. Create fr_fr.js with translations
// 2. Update translation.js
import en_us from './en_us';
import fr_fr from './fr_fr';

const languages = {
  en_us,
  fr_fr,
};

// 3. Update coreTranslation.js
const coreTranslation = ['en_us', 'fr_fr'];
```

### 1.3 Using Translations in Components

The system uses the `useLanguage` hook to access translations within components:

```javascript
import useLanguage from '@/locale/useLanguage';

function MyComponent() {
  const translate = useLanguage();
  
  return <div>{translate('my_translation_key')}</div>;
}
```

Sources: [frontend/src/pages/Taxes/index.jsx:3-11](), [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:16-33]()

## 2. Form Customization

Forms are a central part of the IDURAR system. You can customize existing forms or create new ones to fit your business requirements.

### 2.1 Form Architecture

```mermaid
graph TD
    subgraph "Form Structure"
        A["Form Component"] --> B["Form.Item Components"]
        B --> C["Input Components"]
    end
    
    subgraph "Input Components"
        C --> D["Basic Inputs"]
        C --> E["Custom Inputs"]
        C --> F["Complex Form Components"]
    end
    
    subgraph "Basic Inputs"
        D --> D1["Input"]
        D --> D2["InputNumber"]
        D --> D3["Select"]
        D --> D4["Switch"]
        D --> D5["DatePicker"]
    end
    
    subgraph "Custom Inputs"
        E --> E1["AutoCompleteAsync"]
        E --> E2["SelectAsync"]
        E --> E3["MoneyInputFormItem"]
    end
    
    subgraph "Complex Form Components"
        F --> F1["ItemRow"]
        F --> F2["Form.List"]
    end
    
    subgraph "Integration"
        A --> G["Translation Hook"]
        A --> H["Redux Store"]
        A --> I["Form Logic"]
    end
```

Sources: [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx](), [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx](), [frontend/src/forms/TaxForm.jsx]()

### 2.2 Customizing Existing Forms

To customize existing forms like the Invoice or Quote forms:

1. Locate the form component in the respective module directory (e.g., `frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx`)
2. Modify the form fields, validation rules, or layout as needed
3. Use the existing form components as a guide for structure and best practices

For example, to add a new field to the Invoice form, you would add a new `Form.Item` component within the form's JSX:

```jsx
<Form.Item
  name="customField"
  label={translate('Custom Field')}
  rules={[{ required: true }]}
>
  <Input />
</Form.Item>
```

### 2.3 Creating Custom Form Components

You can create reusable form components similar to the TaxForm:

1. Create a new component file in the `forms` directory
2. Import necessary components from Ant Design
3. Utilize the `useLanguage` hook for translations
4. Define your form structure with Form.Item components

Sources: [frontend/src/forms/TaxForm.jsx](), [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx]()

## 3. Configuration and Settings

IDURAR provides several ways to configure the system through environment variables and settings forms.

### 3.1 Environment Configuration

```mermaid
graph TD
    subgraph "Environment Files"
        A[".env File"] --> B["Environment Variables"]
        C["temp.env"] --> B
    end
    
    subgraph "Configuration Variables"
        B --> D["VITE_FILE_BASE_URL"]
        B --> E["VITE_BACKEND_SERVER"]
        B --> F["PROD"]
    end
    
    subgraph "Application"
        D --> G["File Storage URLs"]
        E --> H["API Endpoints"]
        F --> I["Development/Production Mode"]
    end
```

Sources: [frontend/.env](), [frontend/temp.env]()

The primary configuration file is `.env` in the frontend directory. Key variables include:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| VITE_FILE_BASE_URL | Base URL for file storage | 'http://localhost:8888/' |
| VITE_BACKEND_SERVER | Backend server URL | 'http://your_backend_url_server.com/' |
| PROD | Production mode flag | false |

### 3.2 Settings System

The application has two main settings categories:

1. General Settings: Date formats, company email, etc.
2. Finance Settings: Invoice numbers, quote numbers, payment numbers

```mermaid
graph TD
    subgraph "Settings System"
        A["Settings Redux Store"] --> B["General Settings"]
        A --> C["Finance Settings"]
    end
    
    subgraph "General Settings"
        B --> D["Date Format"]
        B --> E["Company Email"]
    end
    
    subgraph "Finance Settings"
        C --> F["Last Invoice Number"]
        C --> G["Last Quote Number"]
        C --> H["Last Payment Number"]
    end
    
    subgraph "Settings Forms"
        I["GeneralSettingForm"] --> B
        J["FinanceSettingsForm"] --> C
    end
```

Sources: [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx](), [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx]()

#### 3.2.1 Customizing Date Formats

The system supports various date formats that can be changed in the General Settings. You can modify the available options by editing the `GeneralSettingForm.jsx` file.

```jsx
// Available date format options
options={[
  { value: 'DD/MM/YYYY', label: 'DD/MM/YYYY' },
  { value: 'MM/DD/YYYY', label: 'MM/DD/YYYY' },
  // Add custom formats here
]}
```

Sources: [frontend/src/modules/SettingModule/GeneralSettingsModule/forms/GeneralSettingForm.jsx:22-72]()

#### 3.2.2 Customizing Finance Settings

Finance settings control the numbering of invoices, quotes, and payments. You can modify the available settings by editing the `SettingsForm.jsx` file.

```jsx
const formItems = [
  {
    label: 'last_invoice_number',
    settingKey: 'last_invoice_number',
    valueType: 'number',
  },
  // Add custom finance settings here
];
```

Sources: [frontend/src/modules/SettingModule/FinanceSettingsModule/SettingsForm.jsx:5-21]()

## 4. Tax System Customization

The IDURAR system includes a customizable tax system that can be adapted to different taxation requirements.

### 4.1 Tax Configuration

```mermaid
graph TD
    subgraph "Tax System"
        A["Tax CRUD Module"] --> B["Tax Form"]
        A --> C["Tax List"]
    end
    
    subgraph "Tax Form Fields"
        B --> D["Tax Name"]
        B --> E["Tax Value (%)"]
        B --> F["Enabled Flag"]
        B --> G["Default Flag"]
    end
    
    subgraph "Tax Usage"
        C --> H["Invoice Form"]
        C --> I["Quote Form"]
    end
    
    subgraph "Tax Calculation"
        H --> J["Calculate Tax Amount"]
        I --> J
    end
```

Sources: [frontend/src/forms/TaxForm.jsx](), [frontend/src/pages/Taxes/index.jsx](), [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:240-265](), [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:241-266]()

### 4.2 Customizing Tax Calculations

Tax calculations are performed in the Invoice and Quote forms. You can customize the tax calculation logic by modifying the `handelTaxChange` function and the tax-related effects in these forms.

```javascript
// Example of tax calculation in forms
const handelTaxChange = (value) => {
  setTaxRate(value / 100);
};

useEffect(() => {
  const currentTotal = calculate.add(calculate.multiply(subTotal, taxRate), subTotal);
  setTaxTotal(Number.parseFloat(calculate.multiply(subTotal, taxRate)));
  setTotal(Number.parseFloat(currentTotal));
}, [subTotal, taxRate]);
```

Sources: [frontend/src/modules/InvoiceModule/Forms/InvoiceForm.jsx:42-58](), [frontend/src/modules/QuoteModule/Forms/QuoteForm.jsx:42-58]()

## 5. Application Structure Customization

Understanding the application structure is essential for making advanced customizations.

### 5.1 Application Initialization Flow

```mermaid
graph TD
    subgraph "Frontend Application"
        A["main.jsx"] --> B["RootApp.jsx"]
        B --> C["IdurarOs.jsx"]
        C --> D["Redux Store"]
        C --> E["Router System"]
    end
    
    subgraph "Module Structure"
        E --> F["Public Routes"]
        E --> G["Private Routes"]
        G --> H["ERP Modules"]
        H --> I["Invoice Module"]
        H --> J["Quote Module"]
        H --> K["Payment Module"]
        H --> L["Settings Module"]
    end
    
    subgraph "Component Hierarchy"
        I --> M["Forms"]
        I --> N["List Views"]
        I --> O["Detail Views"]
    end
```

Sources: [frontend/src/main.jsx](), [frontend/src/RootApp.jsx]()

### 5.2 Customization Entry Points

The main customization entry points in the application are:

1. **Module level**: Customize existing modules or add new ones
2. **Component level**: Create or modify UI components
3. **Redux level**: Extend the state management
4. **API level**: Customize API requests and responses

## 6. Best Practices for Customization

When customizing the IDURAR ERP/CRM system, follow these best practices:

1. **Keep translations organized**: When adding new text, always use the translation system instead of hardcoding strings.
2. **Maintain form structure**: Follow the established patterns for form creation to ensure consistency.
3. **Use environment variables** for configuration that may change between environments.
4. **Leverage existing components** whenever possible instead of creating new ones.
5. **Test thoroughly** after making customizations, especially those affecting calculations or core functionality.

## 7. Troubleshooting Customizations

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Translations not working | Missing translation key | Add the key to the appropriate language file |
| Form validation errors | Incorrect rules configuration | Check the validation rules in Form.Item |
| Settings not saving | Redux store not updated | Verify the settings reducer and actions |
| UI components not rendering | Missing imports or props | Check component imports and required props |
| API communication issues | Incorrect backend URL | Verify the VITE_BACKEND_SERVER environment variable |

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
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
- [frontend/src/config/serverApiConfig.js](frontend/src/config/serverApiConfig.js)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [image.png](image.png)

</details>



This page provides detailed instructions for deploying the IDURAR ERP/CRM system to production environments. It covers environment configuration, backend and frontend deployment, database setup, and various deployment platforms and strategies. For information about local development setup, refer to [Installation Guide](#1.2).

## System Requirements

Before deploying IDURAR, ensure your environment meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Node.js   | 20.9.0      |
| npm       | 10.2.4      |
| MongoDB   | 4.4 or higher |
| Storage   | Minimum 1GB for application, more depending on your data needs |
| Memory    | Minimum 1GB RAM |

Sources: [backend/package.json:4-7](), [frontend/package.json:4-7]()

## Deployment Architecture

### High-Level Deployment Architecture

```mermaid
flowchart TB
    subgraph "User"
        browser["Web Browser"]
    end

    subgraph "Frontend Server"
        staticFiles["Static Files (HTML/CSS/JS)"]
        reactApp["React Application"]
    end

    subgraph "Backend Server"
        expressServer["Express.js Server"]
        apiEndpoints["API Endpoints"]
        pdfGeneration["PDF Generation Service"]
        emailService["Email Service"]
    end

    subgraph "Database Layer"
        mongoDB[(MongoDB Database)]
    end

    subgraph "File Storage"
        uploads["Upload Storage"]
        downloads["Download Storage"]
    end

    browser --> staticFiles
    staticFiles --> reactApp
    reactApp --> expressServer
    expressServer --> apiEndpoints
    apiEndpoints --> mongoDB
    apiEndpoints --> pdfGeneration
    apiEndpoints --> emailService
    apiEndpoints --> uploads
    pdfGeneration --> downloads
```

Sources: [frontend/src/config/serverApiConfig.js:1-16](), [backend/package.json:8-15]()

### Deployment Communication Flow

```mermaid
sequenceDiagram
    participant User as "User's Browser"
    participant Static as "Static File Server"
    participant FE as "Frontend App"
    participant BE as "Backend API Server"
    participant DB as "MongoDB"
    participant Storage as "File Storage"
    
    User->>Static: Request application
    Static->>User: Serve HTML/CSS/JS files
    User->>FE: Execute React application
    FE->>BE: API requests (authentication, data)
    BE->>DB: Query or update data
    DB->>BE: Return data
    BE->>Storage: Store/retrieve files
    Storage->>BE: File data
    BE->>FE: API response
    FE->>User: Update UI with data
```

Sources: [frontend/src/apps/IdurarOs.jsx:1-73](), [frontend/src/config/serverApiConfig.js:1-16]()

## Environment Configuration

### Backend Environment Setup

Create a `.env` file in the backend directory with the following variables:

```
# Database connection
DATABASE=your-mongodb-uri

# JWT authentication
JWT_SECRET=your-jwt-secret
JWT_EXPIRE=30d

# Server configuration
PORT=8888
NODE_ENV=production

# Email configuration (if using email services)
EMAIL_SERVICE=your-email-service
EMAIL_USERNAME=your-email-username
EMAIL_PASSWORD=your-email-password
```

Sources: [INSTALLATION-INSTRUCTIONS.md:21-33]()

### Frontend Environment Setup

Create a `.env` file in the frontend directory with:

```
VITE_BACKEND_SERVER=https://your-backend-url.com/
VITE_FILE_BASE_URL=https://your-file-storage-url.com/
```

Sources: [frontend/src/config/serverApiConfig.js:1-16]()

## Deployment Process

### Backend Deployment

1. Clone the repository
   ```bash
   git clone https://github.com/idurar/idurar-erp-crm.git
   cd idurar-erp-crm/backend
   ```

2. Install dependencies
   ```bash
   npm install
   ```

3. Run the setup script to initialize the database
   ```bash
   npm run setup
   ```

4. Start the production server
   ```bash
   npm run production
   npm start
   ```

For long-running processes, consider using a process manager like PM2:

```bash
npm install -g pm2
pm2 start src/server.js --name "idurar-backend"
```

Sources: [backend/package.json:8-15](), [INSTALLATION-INSTRUCTIONS.md:36-67]()

### Frontend Deployment

1. Navigate to the frontend directory
   ```bash
   cd ../frontend
   ```

2. Install dependencies
   ```bash
   npm install
   ```

3. Build the application for production
   ```bash
   npm run build
   ```

4. The build output will be in the `dist` directory, which can be served using any static file server.

Sources: [frontend/package.json:30-36](), [INSTALLATION-INSTRUCTIONS.md:71-91]()

## Deployment Platforms

### Self-Hosted Deployment

For self-hosted deployments, you'll need:
- A server with Node.js installed
- MongoDB database (either on the same server or as a separate service)
- Nginx or Apache to serve the frontend and proxy API requests to the backend

#### Sample Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8888;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Downloads
    location /download/ {
        proxy_pass http://localhost:8888/download/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Docker Deployment

While not explicitly documented in the provided files, Docker can be used for containerized deployment:

1. Create a `Dockerfile` for the backend:
   ```dockerfile
   FROM node:20.9.0
   WORKDIR /app
   COPY package*.json ./
   RUN npm install
   COPY . .
   EXPOSE 8888
   CMD ["npm", "start"]
   ```

2. Create a `Dockerfile` for the frontend:
   ```dockerfile
   FROM node:20.9.0 as build
   WORKDIR /app
   COPY package*.json ./
   RUN npm install
   COPY . .
   RUN npm run build

   FROM nginx:alpine
   COPY --from=build /app/dist /usr/share/nginx/html
   COPY nginx.conf /etc/nginx/conf.d/default.conf
   EXPOSE 80
   CMD ["nginx", "-g", "daemon off;"]
   ```

3. Use Docker Compose for orchestration:
   ```yaml
   version: '3'
   services:
     mongodb:
       image: mongo:latest
       volumes:
         - mongo-data:/data/db
       ports:
         - "27017:27017"
     
     backend:
       build: ./backend
       restart: always
       depends_on:
         - mongodb
       environment:
         - DATABASE=mongodb://mongodb:27017/idurar
         - NODE_ENV=production
         - PORT=8888
       ports:
         - "8888:8888"
     
     frontend:
       build: ./frontend
       restart: always
       ports:
         - "80:80"
       depends_on:
         - backend

   volumes:
     mongo-data:
   ```

### Cloud Platform Deployment

IDURAR can be deployed to various cloud platforms:

#### DigitalOcean (Recommended/Sponsor)

IDURAR documentation mentions DigitalOcean as a sponsor, making it a recommended choice:

1. Create a Droplet (virtual machine)
2. Set up MongoDB using either a managed database service or install it on your Droplet
3. Follow the self-hosted deployment steps

#### Other Cloud Options

- **AWS**: Deploy using EC2 instances or container services like ECS/EKS
- **Google Cloud**: Use Compute Engine, Cloud Run, or GKE
- **Azure**: Deploy with App Service or AKS
- **Heroku**: Deploy backend as an app and frontend to a static hosting service

Sources: [README.md:61-64]()

## Database Setup and Migration

### Initial Database Setup

The system includes a setup script that initializes the database with required collections and default admin user:

```bash
npm run setup
```

This will create:
- Admin user with default credentials
- Required collections and indexes
- Default application settings

### Data Migration

For migrating data between environments:

1. Use MongoDB export/import tools:
   ```bash
   # Export from source
   mongodump --uri="mongodb://source-db-uri" --out=backup

   # Import to destination
   mongorestore --uri="mongodb://destination-db-uri" backup
   ```

2. Alternatively, use the built-in upgrade script:
   ```bash
   npm run upgrade
   ```

Sources: [backend/package.json:8-15](), [INSTALLATION-INSTRUCTIONS.md:52-59]()

## Security Considerations

### Production Security Checklist

1. **Use HTTPS**: Configure SSL/TLS for all traffic
2. **Secure MongoDB**: Use authentication and network restrictions
3. **Environment Variables**: Never commit sensitive information to version control
4. **Rate Limiting**: The backend uses express-rate-limit to prevent abuse
5. **Input Validation**: Ensure all user inputs are validated (already implemented)
6. **Regular Updates**: Keep dependencies updated to patch security vulnerabilities

### Authentication Security

The system uses JWT (JSON Web Tokens) for authentication. Ensure:
- You set a strong `JWT_SECRET` in environment variables
- Configure appropriate token expiration period
- Store tokens securely on client-side

Sources: [backend/package.json:16-42]()

## Post-Deployment Tasks

### System Verification

After deployment, verify that:
1. Frontend loads correctly
2. Authentication works (login/logout)
3. Basic CRUD operations function
4. File uploads/downloads work
5. PDF generation works
6. Email notifications work (if configured)

### Regular Maintenance

Establish these maintenance routines:
1. Regular database backups
2. Monitoring system resources
3. Checking application logs for errors
4. Updating dependencies periodically
5. Monitoring disk space for uploads/generated files

## Troubleshooting

### Common Issues

1. **MongoDB Connection Errors**:
   - Check if MongoDB is running
   - Verify connection string in environment variables
   - Ensure network connectivity between application and database

2. **Frontend API Connection Issues**:
   - Verify backend server is running
   - Check CORS settings
   - Confirm correct API URL in frontend configuration

3. **File Upload Problems**:
   - Check file upload directory permissions
   - Verify storage configuration
   - Ensure appropriate disk space is available

4. **Node.js Version Compatibility**:
   - The application requires Node.js 20.9.0
   - If experiencing OpenSSL errors, see workarounds in [INSTALLATION-INSTRUCTIONS.md:93-132]()

### Getting Help

If you encounter issues during deployment, consider:
1. Checking the GitHub repository issues section
2. Consulting the documentation
3. Reaching out to the community
4. For commercial support, contact the IDURAR team at hello@idurarapp.com

Sources: [README.md:95-117](), [INSTALLATION-INSTRUCTIONS.md:93-132]()

## Deployment Architecture - Technical Detail

```mermaid
flowchart TB
    subgraph "Client"
        browser["Web Browser"]
    end

    subgraph "Frontend"
        vite["Vite Server/Build"]
        react["React Application"]
        redux["Redux Store"]
        antd["Ant Design UI"]
        apiClient["API Client Layer"]
    end

    subgraph "Backend"
        express["Express.js Server (server.js)"]
        routes["API Routes"]
        controllers["Controllers"]
        middleware["Middleware"]
        models["Mongoose Models"]
        services["Services (PDF/Email)"]
    end

    subgraph "Database"
        mongodb[(MongoDB)]
        collections["Collections (Admin, Invoice, Quote, etc.)"]
    end

    subgraph "External"
        s3["AWS S3/File Storage"]
        emailProvider["Email Service"]
    end

    browser --> vite
    vite --> react
    react --> redux
    react --> antd
    react --> apiClient
    apiClient --> express
    express --> routes
    routes --> middleware
    middleware --> controllers
    controllers --> models
    models --> mongodb
    mongodb --> collections
    controllers --> services
    services --> s3
    services --> emailProvider
```

Sources: [backend/package.json:16-42](), [frontend/package.json:9-29](), [frontend/src/config/serverApiConfig.js:1-16]()