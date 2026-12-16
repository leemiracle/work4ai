<!-- source: DeepWiki mcp.deepwiki.com · repo idurar/idurar-erp-crm · page 3 Backend Architecture · fetched 2026-11-17 -->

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

