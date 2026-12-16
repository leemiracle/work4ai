<!-- source: DeepWiki mcp.deepwiki.com · repo dingdangdog/cashbook · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/manifest.json](public/manifest.json)

</details>



This document provides a technical overview of the Cashbook application, a self-hosted personal finance management system. Cashbook enables users to track financial transactions, analyze spending patterns, and manage multiple ledgers with data isolation between users. The system is built using modern web technologies and designed for containerized deployment.

For detailed deployment instructions, see [Getting Started](#2). For information about specific features like data import/export, see [Data Import and Export](#4.2). For administrative functions, see [Administration](#5).

## Purpose and Architecture

Cashbook is a full-stack web application that provides comprehensive personal finance management capabilities. The system follows a multi-layered architecture with clear separation between presentation, business logic, and data persistence layers.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Nuxt.js Frontend<br/>Vue.js + Vuetify]
        PWA[Progressive Web App<br/>Manifest + Service Worker]
    end
    
    subgraph "Application Layer"
        SERVER[Nuxt.js Server<br/>SSR + API Routes]
        AUTH[JWT Authentication<br/>Middleware Protection]
        FLOWS[Flow Management<br/>Transaction Processing]
        ANALYTICS[Analytics Engine<br/>Chart Generation]
    end
    
    subgraph "Data Layer"
        PRISMA[Prisma ORM<br/>Type-safe DB Access]
        DB[(PostgreSQL Database<br/>Multi-DB Support)]
    end
    
    subgraph "External Systems"
        CSV[CSV Import/Export<br/>Alipay, WeChat, JD]
        FILES[File Storage<br/>Receipt Images]
        DOCKER[Docker Containers<br/>Multi-architecture]
    end
    
    UI --> SERVER
    UI --> PWA
    SERVER --> AUTH
    SERVER --> FLOWS
    SERVER --> ANALYTICS
    SERVER --> PRISMA
    PRISMA --> DB
    FLOWS --> CSV
    FLOWS --> FILES
    SERVER --> DOCKER
```

**System Component Mapping:**
- `UI` corresponds to pages in `/pages/` directory and components in `/components/`
- `SERVER` maps to `/server/api/` routes and `/server/middleware/`
- `PRISMA` represents the ORM layer defined in `/prisma/schema.prisma`
- `FLOWS` refers to flow management logic in `/server/api/flow/` endpoints
- `AUTH` implements JWT authentication in `/server/utils/common.ts`

Sources: [README.md:24-84](), [package.json:14-27](), [Dockerfile:1-56]()

## Core Technology Stack

Cashbook leverages a modern JavaScript technology stack optimized for performance and developer experience:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Frontend Framework** | Nuxt.js 3.15.4 | Vue.js-based full-stack framework with SSR |
| **UI Library** | Vuetify | Material Design components for Vue.js |
| **Database ORM** | Prisma 6.9.0 | Type-safe database access and migrations |
| **Authentication** | JWT | Stateless token-based authentication |
| **Charts** | ECharts 5.6.0 | Data visualization and analytics |
| **Styling** | Tailwind CSS | Utility-first CSS framework |
| **Internationalization** | Nuxt i18n | Multi-language support |
| **File Processing** | XLSX, JSZip | Spreadsheet and archive handling |

### Database Support Matrix

```mermaid
graph LR
    CASHBOOK[Cashbook Application]
    
    subgraph "Supported Databases"
        PGSQL["PostgreSQL<br/>(Default)"]
        MYSQL["MySQL<br/>(Variant)"]
        SQLITE["SQLite<br/>(Variant)"]
        SQLSERVER["SQL Server<br/>(Variant)"]
    end
    
    CASHBOOK --> PGSQL
    CASHBOOK --> MYSQL
    CASHBOOK --> SQLITE
    CASHBOOK --> SQLSERVER
```

The system provides Docker images for different database backends:
- `latest` - PostgreSQL (default)
- `latest-mysql` - MySQL variant
- `latest-sqlite` - SQLite variant  
- `latest-sqlserver` - SQL Server variant

Sources: [package.json:14-31](), [README.md:45-51](), [docker/docker-compose.yaml:1-36]()

## Key Functional Areas

### Flow Management System

The core of Cashbook is the `Flow` entity representing financial transactions. The flow management system handles:

```mermaid
graph TD
    subgraph "Flow Data Sources"
        MANUAL[Manual Entry<br/>Flow Edit Dialog]
        CSV_ALIPAY[Alipay CSV<br/>Import]
        CSV_WECHAT[WeChat CSV<br/>Import]  
        CSV_JD[JD Finance CSV<br/>Import]
        JSON_BACKUP[JSON Backup<br/>System Import]
    end
    
    subgraph "Flow Processing"
        CONVERTER[flowConvert.ts<br/>Data Transformation]
        VALIDATOR[Form Validation<br/>Input Rules]
        PROCESSOR[Flow Processor<br/>Auto-categorization]
    end
    
    subgraph "Flow Storage"
        FLOW_TABLE[Flow Table<br/>Transaction Records]
        TYPE_RELATION[TypeRelation Table<br/>Category Mappings]
        BOOK_TABLE[Book Table<br/>Ledger Organization]
    end
    
    MANUAL --> VALIDATOR
    CSV_ALIPAY --> CONVERTER
    CSV_WECHAT --> CONVERTER
    CSV_JD --> CONVERTER
    JSON_BACKUP --> PROCESSOR
    
    CONVERTER --> PROCESSOR
    VALIDATOR --> PROCESSOR
    PROCESSOR --> FLOW_TABLE
    PROCESSOR --> TYPE_RELATION
    FLOW_TABLE --> BOOK_TABLE
```

**Flow Entity Structure:**
- Transaction type (`flowType`): Income/Expense classification
- Industry type (`industryType`): Spending category
- Payment method (`payType`): Payment channel used
- Amount (`money`): Transaction value
- Description (`name`, `description`): Transaction details
- Receipt (`invoice`): Optional image attachment

Sources: [README.md:55-84]()

### Analytics and Visualization

The analytics system provides comprehensive financial insights through multiple chart types:

```mermaid
graph TB
    subgraph "Data Sources"
        FLOW_DATA[Flow Records<br/>Database Queries]
        DATE_FILTER[Date Range<br/>Month/Year Filters]
        BOOK_FILTER[Book Selection<br/>Multi-ledger Support]
    end
    
    subgraph "Chart Types"
        PIE_EXPENSE[Expense Type<br/>Pie Chart]
        PIE_PAYMENT[Payment Method<br/>Pie Chart]
        LINE_DAILY[Daily Flow<br/>Line Chart]
        BAR_MONTHLY[Monthly Flow<br/>Bar Chart]
        PIE_OWNERSHIP[Flow Ownership<br/>Pie Chart]
    end
    
    subgraph "Analytics Engine"
        ECHARTS[ECharts Renderer<br/>Chart Generation]
        CALENDAR[Calendar View<br/>Daily Summaries]
    end
    
    FLOW_DATA --> PIE_EXPENSE
    FLOW_DATA --> PIE_PAYMENT
    FLOW_DATA --> LINE_DAILY
    FLOW_DATA --> BAR_MONTHLY
    FLOW_DATA --> PIE_OWNERSHIP
    
    DATE_FILTER --> ECHARTS
    BOOK_FILTER --> ECHARTS
    
    PIE_EXPENSE --> ECHARTS
    PIE_PAYMENT --> ECHARTS
    LINE_DAILY --> ECHARTS
    BAR_MONTHLY --> ECHARTS
    PIE_OWNERSHIP --> ECHARTS
    
    FLOW_DATA --> CALENDAR
```

Sources: [README.md:67-73](), [package.json:20,24]()

## Database Schema and Data Model

The system uses a relational database schema with the following core entities:

```mermaid
erDiagram
    SystemSetting {
        int id PK
        text title
        text description
        text version
        boolean openRegister
        timestamp createDate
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
        int eliminate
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
```

**Key Database Features:**
- **Multi-tenancy**: User-based data isolation through `userId` foreign keys
- **Multi-ledger**: Book-based transaction organization with `bookId` references
- **Type mapping**: `TypeRelation` enables custom category mappings for imported data
- **Budget tracking**: `Plan` entity supports monthly budget limits and usage tracking
- **Soft delete**: `eliminate` field enables transaction reconciliation without data loss

Sources: Database schema inferred from application structure and README features

## Deployment Architecture

Cashbook uses a containerized deployment strategy with Docker:

### Container Architecture

```mermaid
graph TB
    subgraph "Build Stage"
        NODE_BUILDER[Node.js 20 Alpine<br/>Builder Container]
        NPM_INSTALL[NPM Dependencies<br/>Package Installation]
        PRISMA_GEN[Prisma Generate<br/>Client Generation]
        NUXT_BUILD[Nuxt Build<br/>Production Bundle]
    end
    
    subgraph "Runtime Stage"
        NODE_RUNNER[Node.js 20 Alpine<br/>Runtime Container]
        APP_FILES[Application Files<br/>.output Directory]
        PRISMA_CLI[Prisma CLI<br/>Database Migrations]
        ENTRYPOINT[entrypoint.sh<br/>Startup Script]
    end
    
    subgraph "External Services"
        DATABASE[PostgreSQL 17.4<br/>Alpine Container]
        VOLUMES[Host Volumes<br/>Data Persistence]
    end
    
    NODE_BUILDER --> NPM_INSTALL
    NPM_INSTALL --> PRISMA_GEN
    PRISMA_GEN --> NUXT_BUILD
    NUXT_BUILD --> NODE_RUNNER
    
    NODE_RUNNER --> APP_FILES
    NODE_RUNNER --> PRISMA_CLI
    NODE_RUNNER --> ENTRYPOINT
    
    NODE_RUNNER --> DATABASE
    NODE_RUNNER --> VOLUMES
```

**Container Configuration:**
- **Application Port**: 9090 (configurable via `PORT` environment variable)
- **Data Volume**: `/app/data` for file storage (receipts, exports)
- **Database Volume**: `/var/lib/postgresql/data` for database persistence
- **Environment Variables**: Database connection, authentication secrets, admin credentials

**Multi-Architecture Support:**
- x86_64 and ARM64 builds available
- Separate variants for different database backends
- Automated builds via GitHub Actions CI/CD pipeline

Sources: [Dockerfile:1-56](), [docker/docker-compose.yaml:1-36](), [README.md:45-53]()

## Configuration and Environment

The application uses environment variables for configuration management:

| Variable | Purpose | Example |
|----------|---------|---------|
| `DATABASE_URL` | Database connection string | `postgresql://user:pass@host:5432/db` |
| `NUXT_DATA_PATH` | File storage directory | `/app/data` |
| `NUXT_AUTH_SECRET` | JWT signing secret | `auth123` |
| `NUXT_ADMIN_USERNAME` | Admin interface username | `admin` |
| `NUXT_ADMIN_PASSWORD` | Admin interface password (hashed) | `fb35e9343a1c095ce...` |
| `PORT` | Application server port | `9090` |

**Security Considerations:**
- Admin passwords are stored as SHA-256 hashes
- JWT tokens use configurable secrets for signing
- Database credentials should be modified from defaults for production deployment

Sources: [Dockerfile:38-49](), [.env:1-11](), [docker/docker-compose.yaml:12-18]()

---

