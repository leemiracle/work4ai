<!-- source: DeepWiki mcp.deepwiki.com · repo dingdangdog/cashbook · page 3 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [assets/css/calendar.css](assets/css/calendar.css)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [layouts/admin.vue](layouts/admin.vue)
- [layouts/public.vue](layouts/public.vue)
- [nuxt.config.ts](nuxt.config.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pages/calendar/index.client.vue](pages/calendar/index.client.vue)
- [pages/login.vue](pages/login.vue)
- [prisma/migrations/20250116134313_init/migration.sql](prisma/migrations/20250116134313_init/migration.sql)
- [prisma/migrations/migration_lock.toml](prisma/migrations/migration_lock.toml)
- [public/logo.png](public/logo.png)
- [public/manifest.json](public/manifest.json)
- [utils/common.ts](utils/common.ts)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Cashbook application's system architecture, including its technology stack, component structure, data flow, and deployment model. The Cashbook application is a personal finance management system built with Nuxt.js that supports multi-user environments, multiple accounting books, and various data import/export capabilities.

For information about specific features and functionality, see [Core Features](#4). For deployment and infrastructure details, see [Getting Started](#2). For development setup and contribution guidelines, see [Development](#7).

## Technology Stack Overview

The Cashbook application is built on a modern full-stack JavaScript architecture using Nuxt.js as the primary framework.

```mermaid
graph TB
    subgraph "Frontend Layer"
        Nuxt["Nuxt.js 3.15.4<br/>SSR Framework"]
        Vue["Vue.js<br/>Reactive Framework"]
        Vuetify["Vuetify UI Library<br/>Material Design"]
        TailwindCSS["TailwindCSS<br/>Utility Styling"]
        ECharts["ECharts<br/>Data Visualization"]
        PWA["PWA Support<br/>manifest.json"]
    end
    
    subgraph "Backend Layer"
        NuxtServer["Nuxt Server<br/>API Routes"]
        JWT["JWT Authentication<br/>jsonwebtoken"]
        Middleware["Auth Middleware<br/>Route Protection"]
        FileHandling["File Processing<br/>xlsx, jszip"]
    end
    
    subgraph "Data Layer"
        Prisma["Prisma ORM 6.9.0<br/>Type-safe Database Access"]
        PostgreSQL["PostgreSQL<br/>Primary Database"]
        MySQL["MySQL<br/>Alternative Database"]
        SQLite["SQLite<br/>Lightweight Option"]
        SQLServer["SQL Server<br/>Enterprise Option"]
    end
    
    subgraph "Deployment"
        Docker["Docker Containers<br/>Multi-architecture"]
        NodeJS["Node.js 20 Alpine<br/>Runtime Environment"]
    end
    
    Nuxt --> Vue
    Nuxt --> Vuetify
    Nuxt --> TailwindCSS
    Vue --> ECharts
    Nuxt --> NuxtServer
    NuxtServer --> JWT
    NuxtServer --> Middleware
    NuxtServer --> FileHandling
    NuxtServer --> Prisma
    Prisma --> PostgreSQL
    Prisma --> MySQL
    Prisma --> SQLite
    Prisma --> SQLServer
    Docker --> NodeJS
    NodeJS --> Nuxt
```

**Sources:** [nuxt.config.ts:1-145](), [package.json:1-32](), [Dockerfile:1-57]()

## Application Architecture

The system follows a layered architecture pattern with clear separation between presentation, business logic, and data persistence layers.

```mermaid
graph TB
    subgraph "Presentation Layer"
        PublicLayout["layouts/public.vue<br/>Main Application Layout"]
        AdminLayout["layouts/admin.vue<br/>Administrative Interface"]
        Pages["pages/<br/>Route Components"]
        Components["components/<br/>Reusable UI Components"]
        Dialogs["Dialog Components<br/>Modal Interactions"]
    end
    
    subgraph "Business Logic Layer"
        ServerAPI["server/api/<br/>REST API Endpoints"]
        AdminAPI["server/api/admin/<br/>Admin API Routes"]
        EntryAPI["server/api/entry/<br/>Flow Management API"]
        AuthMiddleware["middleware/auth.ts<br/>Authentication Guard"]
        Utils["utils/<br/>Common Utilities"]
    end
    
    subgraph "Data Access Layer"
        PrismaClient["@prisma/client<br/>Database Client"]
        DatabaseSchemas["prisma/schema.prisma<br/>Data Models"]
        Migrations["prisma/migrations/<br/>Database Versioning"]
    end
    
    subgraph "External Services"
        FileStorage["File System<br/>Receipt Images"]
        CSVImport["CSV Processing<br/>Bank Data Import"]
        JSONExport["JSON Export<br/>Data Backup"]
    end
    
    PublicLayout --> ServerAPI
    AdminLayout --> AdminAPI
    Pages --> EntryAPI
    Components --> Utils
    ServerAPI --> AuthMiddleware
    AdminAPI --> AuthMiddleware
    EntryAPI --> PrismaClient
    ServerAPI --> PrismaClient
    AdminAPI --> PrismaClient
    PrismaClient --> DatabaseSchemas
    DatabaseSchemas --> Migrations
    ServerAPI --> FileStorage
    EntryAPI --> CSVImport
    EntryAPI --> JSONExport
```

**Sources:** [layouts/public.vue:1-376](), [layouts/admin.vue:1-193](), [nuxt.config.ts:46-52]()

## Core Data Models and Database Schema

The application uses Prisma ORM to manage database interactions with a well-defined schema supporting multi-user and multi-book functionality.

```mermaid
erDiagram
    SystemSetting {
        int id PK
        text title
        text description
        text keywords
        text version
        boolean openRegister
        timestamp createDate
        timestamp updateBy
    }
    
    User {
        int id PK
        text username
        text password
        text name
        text email UK
        timestamp createDate
    }
    
    Book {
        int id PK
        text bookId UK
        text bookName
        int userId FK
        timestamp createDate
    }
    
    Flow {
        int id PK
        int userId FK
        text bookId FK
        text day
        text flowType
        text industryType
        text payType
        double money
        text name
        text description
        text invoice
    }
    
    Plan {
        int id PK
        text bookId FK
        text month
        double limitMoney
        double usedMoney
    }
    
    TypeRelation {
        int id PK
        int userId FK
        text bookId FK
        text source
        text target
    }
    
    User ||--o{ Book : "owns"
    User ||--o{ Flow : "creates"
    User ||--o{ TypeRelation : "configures"
    Book ||--o{ Flow : "contains"
    Book ||--o{ Plan : "budgets"
    Book ||--o{ TypeRelation : "categorizes"
    SystemSetting ||--|| User : "system_config"
```

**Sources:** [prisma/migrations/20250116134313_init/migration.sql:1-80](), [prisma/migrations/migration_lock.toml:1-3]()

## Authentication and Security Architecture

The application implements a comprehensive authentication system with role-based access control.

```mermaid
graph TD
    subgraph "Authentication Flow"
        LoginPage["pages/login.vue<br/>Login Interface"]
        RegisterForm["Registration Form<br/>User Creation"]
        AuthAPI["server/api/login.ts<br/>Authentication Endpoint"]
        JWTGeneration["JWT Token Generation<br/>jsonwebtoken"]
        SessionStorage["Cookie Storage<br/>Authorization Token"]
    end
    
    subgraph "Authorization Layer"
        AuthMiddleware["middleware/auth.ts<br/>Route Protection"]
        AdminMiddleware["Admin Route Guards<br/>Role Verification"]
        PublicRoutes["Public Access Routes<br/>Unauthenticated"]
        ProtectedRoutes["Protected Routes<br/>Authenticated Users"]
        AdminRoutes["Admin Routes<br/>Administrative Access"]
    end
    
    subgraph "Security Configuration"
        NuxtConfig["nuxt.config.ts<br/>Runtime Config"]
        AuthSecret["NUXT_AUTH_SECRET<br/>JWT Signing Key"]
        AdminCredentials["NUXT_ADMIN_USERNAME<br/>NUXT_ADMIN_PASSWORD"]
        PasswordHashing["Password Encryption<br/>Secure Storage"]
    end
    
    LoginPage --> AuthAPI
    RegisterForm --> AuthAPI
    AuthAPI --> JWTGeneration
    JWTGeneration --> SessionStorage
    SessionStorage --> AuthMiddleware
    AuthMiddleware --> ProtectedRoutes
    AdminMiddleware --> AdminRoutes
    AuthMiddleware --> PublicRoutes
    NuxtConfig --> AuthSecret
    NuxtConfig --> AdminCredentials
    AuthAPI --> PasswordHashing
```

**Sources:** [pages/login.vue:1-318](), [layouts/public.vue:1-376](), [nuxt.config.ts:37-44](), [Dockerfile:43-47]()

## Component Architecture and UI Structure

The frontend architecture leverages Vue.js components with Vuetify for consistent Material Design styling.

```mermaid
graph TB
    subgraph "Layout Components"
        PublicLayoutVue["layouts/public.vue<br/>Main Application Shell"]
        AdminLayoutVue["layouts/admin.vue<br/>Admin Interface Shell"]
        NavigationDrawer["v-navigation-drawer<br/>Side Navigation"]
        AppBar["v-app-bar<br/>Top Navigation"]
        ThemeToggle["Theme Switching<br/>Light/Dark Mode"]
    end
    
    subgraph "Page Components"
        CalendarPage["pages/calendar/index.client.vue<br/>Financial Calendar View"]
        FlowsPage["pages/flows/<br/>Transaction Management"]
        AnalysisPage["pages/analysis/<br/>Financial Analytics"]
        BooksPage["pages/books/<br/>Account Book Management"]
        AdminPages["pages/admin/<br/>System Administration"]
    end
    
    subgraph "Reusable Components"
        FlowEditDialog["components/dialog/FlowEditDialog.vue<br/>Transaction Form"]
        BookDialog["components/dialog/BookDialog.vue<br/>Book Management"]
        DataTables["Data Table Components<br/>Pagination & Filtering"]
        ChartComponents["Chart Components<br/>ECharts Integration"]
        GlobalComponents["Global Alert/Confirm<br/>System Notifications"]
    end
    
    subgraph "State Management"
        SystemConfig["utils/store.ts<br/>System Configuration"]
        UserInfo["Global User State<br/>Authentication Status"]
        LocalStorage["Browser Storage<br/>User Preferences"]
        ReactiveFlags["utils/flag.ts<br/>UI State Flags"]
    end
    
    PublicLayoutVue --> NavigationDrawer
    PublicLayoutVue --> AppBar
    PublicLayoutVue --> ThemeToggle
    AdminLayoutVue --> NavigationDrawer
    NavigationDrawer --> CalendarPage
    NavigationDrawer --> FlowsPage
    NavigationDrawer --> AnalysisPage
    NavigationDrawer --> BooksPage
    AdminLayoutVue --> AdminPages
    CalendarPage --> FlowEditDialog
    FlowsPage --> DataTables
    AnalysisPage --> ChartComponents
    PublicLayoutVue --> GlobalComponents
    SystemConfig --> UserInfo
    UserInfo --> LocalStorage
    FlowEditDialog --> ReactiveFlags
```

**Sources:** [layouts/public.vue:42-114](), [pages/calendar/index.client.vue:1-689](), [nuxt.config.ts:92-131]()

## Data Flow and API Architecture

The application implements a RESTful API structure with clear separation between public and administrative endpoints.

```mermaid
graph LR
    subgraph "Client Requests"
        UIComponents["UI Components<br/>User Interactions"]
        APIRequests["doApi Utility<br/>HTTP Client"]
        FormSubmissions["Form Data<br/>User Input"]
        FileUploads["File Uploads<br/>CSV/Images"]
    end
    
    subgraph "Server API Routes"
        PublicAPI["server/api/<br/>Public Endpoints"]
        AdminAPI["server/api/admin/<br/>Admin Endpoints"]
        EntryAPI["server/api/entry/<br/>Flow Management"]
        AuthAPI["server/api/auth/<br/>Authentication"]
        AnalyticsAPI["server/api/analytics/<br/>Reporting"]
    end
    
    subgraph "Business Logic"
        FlowProcessor["Flow Processing<br/>Transaction Logic"]
        DataConverter["Data Conversion<br/>CSV/JSON Processing"]
        AnalyticsEngine["Analytics Engine<br/>Chart Generation"]
        ValidationLogic["Data Validation<br/>Business Rules"]
        FileHandler["File Management<br/>Image Storage"]
    end
    
    subgraph "Data Persistence"
        PrismaQueries["Prisma Queries<br/>Database Operations"]
        TransactionMgmt["Transaction Management<br/>ACID Compliance"]
        DataMigration["Schema Migrations<br/>Version Control"]
        BackupRestore["Backup/Restore<br/>Data Export/Import"]
    end
    
    UIComponents --> APIRequests
    FormSubmissions --> APIRequests
    FileUploads --> APIRequests
    APIRequests --> PublicAPI
    APIRequests --> AdminAPI
    APIRequests --> EntryAPI
    APIRequests --> AuthAPI
    APIRequests --> AnalyticsAPI
    
    PublicAPI --> FlowProcessor
    EntryAPI --> DataConverter
    AnalyticsAPI --> AnalyticsEngine
    AdminAPI --> ValidationLogic
    EntryAPI --> FileHandler
    
    FlowProcessor --> PrismaQueries
    DataConverter --> PrismaQueries
    AnalyticsEngine --> PrismaQueries
    ValidationLogic --> TransactionMgmt
    BackupRestore --> DataMigration
```

**Sources:** [layouts/public.vue:17-26](), [nuxt.config.ts:32-36](), [pages/calendar/index.client.vue:243-245]()

## Deployment and Infrastructure Architecture

The application is designed for containerized deployment with support for multiple database backends and architectures.

```mermaid
graph TB
    subgraph "Build Process"
        SourceCode["Source Code<br/>GitHub Repository"]
        GitHubActions["GitHub Actions<br/>CI/CD Pipeline"]
        DockerBuild["Docker Build<br/>Multi-stage Build"]
        ImageVariants["Image Variants<br/>Database-specific Tags"]
    end
    
    subgraph "Container Architecture"
        BaseImage["node:20-alpine3.21<br/>Runtime Environment"]
        AppContainer["Cashbook Container<br/>Port 9090"]
        DatabaseContainer["Database Container<br/>PostgreSQL/MySQL/SQLite"]
        VolumeMapping["Volume Mapping<br/>Data Persistence"]
    end
    
    subgraph "Configuration Management"
        EnvironmentVars["Environment Variables<br/>Runtime Configuration"]
        DatabaseURL["DATABASE_URL<br/>Connection String"]
        AuthConfig["Authentication Config<br/>Secrets Management"]
        DataPath["NUXT_DATA_PATH<br/>File Storage Location"]
    end
    
    subgraph "Docker Compose Setup"
        ComposeFile["docker/docker-compose.yaml<br/>Service Definition"]
        NetworkConfig["Container Networking<br/>Service Communication"]
        HealthChecks["Health Monitoring<br/>Service Status"]
        AutoRestart["Restart Policies<br/>High Availability"]
    end
    
    SourceCode --> GitHubActions
    GitHubActions --> DockerBuild
    DockerBuild --> ImageVariants
    ImageVariants --> BaseImage
    BaseImage --> AppContainer
    AppContainer --> DatabaseContainer
    AppContainer --> VolumeMapping
    
    AppContainer --> EnvironmentVars
    EnvironmentVars --> DatabaseURL
    EnvironmentVars --> AuthConfig
    EnvironmentVars --> DataPath
    
    ComposeFile --> NetworkConfig
    ComposeFile --> HealthChecks
    ComposeFile --> AutoRestart
```

**Sources:** [Dockerfile:1-57](), [docker/docker-compose.yaml:1-36](), [README.md:41-53]()

## Progressive Web Application Features

The application includes PWA capabilities for enhanced user experience across different platforms.

```mermaid
graph TD
    subgraph "PWA Configuration"
        ManifestJSON["public/manifest.json<br/>App Manifest"]
        ServiceWorker["Service Worker<br/>Offline Support"]
        AppIcons["PWA Icons<br/>Multiple Sizes"]
        WebAppConfig["nuxt.config.ts<br/>PWA Settings"]
    end
    
    subgraph "Client-side Features"
        OfflineSupport["Offline Functionality<br/>Cached Resources"]
        ResponsiveDesign["Responsive Layout<br/>Mobile-first Design"]
        TouchOptimized["Touch Interactions<br/>Mobile Gestures"]
        InstallPrompt["Install Prompt<br/>Add to Home Screen"]
    end
    
    subgraph "Performance Optimization"
        CodeSplitting["Code Splitting<br/>Lazy Loading"]
        AssetOptimization["Asset Optimization<br/>Image Compression"]
        Caching["Browser Caching<br/>Resource Management"]
        SSROptimization["SSR Optimization<br/>Fast Initial Load"]
    end
    
    ManifestJSON --> ServiceWorker
    ManifestJSON --> AppIcons
    WebAppConfig --> ManifestJSON
    ServiceWorker --> OfflineSupport
    ResponsiveDesign --> TouchOptimized
    TouchOptimized --> InstallPrompt
    
    CodeSplitting --> AssetOptimization
    AssetOptimization --> Caching
    Caching --> SSROptimization
    WebAppConfig --> CodeSplitting
```

**Sources:** [public/manifest.json:1-34](), [nuxt.config.ts:8-28](), [assets/css/calendar.css:192-242]()

## Integration and Data Processing Architecture

The system supports various data import/export formats and external integrations for financial data management.

```mermaid
graph TD
    subgraph "Data Import Sources"
        AlipayCSV["Alipay CSV<br/>Bank Statement Import"]
        WeChatCSV["WeChat CSV<br/>Payment History"]
        JDFinanceCSV["JD Finance CSV<br/>Financial Records"]
        ManualEntry["Manual Entry<br/>Direct Input"]
        JSONImport["JSON Import<br/>System Backup"]
    end
    
    subgraph "Data Processing Pipeline"
        CSVParser["CSV Parser<br/>xlsx Library"]
        DataValidator["Data Validation<br/>Format Checking"]
        TypeMapper["Type Mapping<br/>Category Conversion"]
        DeduplicationEngine["Deduplication<br/>Duplicate Detection"]
        DataNormalizer["Data Normalization<br/>Standard Format"]
    end
    
    subgraph "Data Export Formats"
        JSONExport["JSON Export<br/>Complete Backup"]
        CSVExport["CSV Export<br/>Spreadsheet Format"]
        AnalyticsExport["Analytics Export<br/>Report Generation"]
        ImageBackup["Image Backup<br/>Receipt Storage"]
    end
    
    subgraph "Analytics and Visualization"
        EChartsIntegration["ECharts Integration<br/>Chart Rendering"]
        MonthlyAnalysis["Monthly Analysis<br/>Spending Patterns"]
        CategoryAnalysis["Category Analysis<br/>Expense Breakdown"]
        CalendarView["Calendar View<br/>Daily Overview"]
    end
    
    AlipayCSV --> CSVParser
    WeChatCSV --> CSVParser
    JDFinanceCSV --> CSVParser
    ManualEntry --> DataValidator
    JSONImport --> DataValidator
    
    CSVParser --> DataValidator
    DataValidator --> TypeMapper
    TypeMapper --> DeduplicationEngine
    DeduplicationEngine --> DataNormalizer
    
    DataNormalizer --> JSONExport
    DataNormalizer --> CSVExport
    DataNormalizer --> AnalyticsExport
    DataNormalizer --> ImageBackup
    
    DataNormalizer --> EChartsIntegration
    EChartsIntegration --> MonthlyAnalysis
    EChartsIntegration --> CategoryAnalysis
    EChartsIntegration --> CalendarView
```

**Sources:** [README.md:55-84](), [nuxt.config.ts:75-86](), [pages/calendar/index.client.vue:464-488]()

## Configuration and Environment Management

The application uses a comprehensive configuration system supporting multiple deployment scenarios and database backends.

| Configuration Category | Environment Variables | File Sources | Purpose |
|------------------------|----------------------|--------------|---------|
| **Application** | `NUXT_APP_VERSION` | [nuxt.config.ts:39]() | Version tracking |
| **Database** | `DATABASE_URL` | [Dockerfile:38]() | Database connection |
| **Authentication** | `NUXT_AUTH_SECRET` | [nuxt.config.ts:41]() | JWT token signing |
| **Admin Access** | `NUXT_ADMIN_USERNAME`, `NUXT_ADMIN_PASSWORD` | [Dockerfile:45-47]() | Admin credentials |
| **File Storage** | `NUXT_DATA_PATH` | [nuxt.config.ts:40]() | Data directory |
| **Development** | `NODE_ENV` | [.env:1]() | Environment mode |

The system supports multiple database variants through Docker image tags:

| Database Type | Docker Tag Pattern | Support Level |
|---------------|-------------------|---------------|
| **PostgreSQL** | `latest`, `latest-pgsql` | Primary (default) |
| **MySQL** | `latest-mysql` | Full support |
| **SQLite** | `latest-sqlite` | Lightweight deployment |
| **SQL Server** | `latest-sqlserver` | Enterprise support |

**Sources:** [nuxt.config.ts:37-44](), [Dockerfile:38-49](), [README.md:45-51](), [.env:1-11]()

---

