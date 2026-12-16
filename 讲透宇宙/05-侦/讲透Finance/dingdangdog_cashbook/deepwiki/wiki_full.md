# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.github/workflows/release-docker.yaml](.github/workflows/release-docker.yaml)
- [.github/workflows/release-mysql-docker.yaml](.github/workflows/release-mysql-docker.yaml)
- [.github/workflows/release-pgsql-docker.yaml](.github/workflows/release-pgsql-docker.yaml)
- [.github/workflows/release-sqlite-docker.yaml](.github/workflows/release-sqlite-docker.yaml)
- [.github/workflows/release-sqlserver-docker.yaml](.github/workflows/release-sqlserver-docker.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/manifest.json](public/manifest.json)

</details>



This document provides instructions for deploying the Cashbook personal finance management application using Docker. It covers system requirements, configuration options, database variants, and basic deployment procedures.

For information about the application's features and functionality, see [Core Features](#4). For administrative tasks and system management, see [Administration](#5). For development setup, see [Development Setup](#7.1).

## Prerequisites

Cashbook requires Docker and Docker Compose for deployment. The system supports multiple database backends and provides pre-built images for different architectures.

**System Requirements:**
- Docker Engine 20.10 or later
- Docker Compose 2.0 or later
- 512MB RAM minimum (1GB recommended)
- 1GB storage space

**Supported Platforms:**
- Linux (amd64, arm64)
- macOS (Intel, Apple Silicon)
- Windows (WSL2 recommended)

## Deployment Architecture

The following diagram shows the containerized deployment structure:

```mermaid
graph TB
    subgraph "Docker Environment"
        subgraph "Application Container"
            APP["Cashbook Application<br/>Port 9090<br/>dingdangdog/cashbook"]
            NUXT["Nuxt.js Server<br/>API + SSR"]
            PRISMA["Prisma ORM<br/>Database Client"]
            DATA["Data Volume<br/>/app/data"]
        end
        
        subgraph "Database Container"
            DB["PostgreSQL Database<br/>Port 5432<br/>postgres:17.4-alpine3.21"]
            DBDATA["Database Volume<br/>/var/lib/postgresql/data"]
        end
        
        subgraph "Host System"
            HOST_DATA["./data<br/>Host Directory"]
            HOST_DB["./db<br/>Host Directory"]
        end
    end
    
    APP --> DB
    NUXT --> PRISMA
    PRISMA --> APP
    DATA --> HOST_DATA
    DBDATA --> HOST_DB
    
    CLIENT["Web Browser<br/>http://localhost:9090"] --> APP
```

Sources: [docker/docker-compose.yaml:1-36](), [Dockerfile:1-57]()

## Quick Start with Docker Compose

The fastest way to deploy Cashbook is using the provided Docker Compose configuration.

### 1. Download Configuration

Create a new directory and download the Docker Compose file:

```bash
mkdir cashbook
cd cashbook
curl -O https://raw.githubusercontent.com/dingdangdog/cashbook/main/docker/docker-compose.yaml
```

### 2. Configure Environment

Edit the `docker-compose.yaml` file to customize your deployment. Key settings to modify:

| Setting | Location | Default | Description |
|---------|----------|---------|-------------|
| Database Password | `db.environment.POSTGRES_PASSWORD` | `postgres` | PostgreSQL password |
| Admin Username | `main.environment.NUXT_ADMIN_USERNAME` | `admin` | Backend admin username |
| Admin Password | `main.environment.NUXT_ADMIN_PASSWORD` | `fb35e...` | Backend admin password (encrypted) |
| Auth Secret | `main.environment.NUXT_AUTH_SECRET` | `auth_secret` | JWT signing secret |
| Application Port | `main.ports` | `9090:9090` | Host port mapping |

### 3. Deploy Application

Start the services using Docker Compose:

```bash
docker-compose up -d
```

### 4. Verify Deployment

Check that both containers are running:

```bash
docker-compose ps
```

Access the application at `http://localhost:9090` and the admin interface at `http://localhost:9090/admin`.

Sources: [docker/docker-compose.yaml:1-36]()

## Database Variants

Cashbook supports multiple database backends through different Docker image tags:

```mermaid
graph LR
    subgraph "Docker Hub Repository"
        REPO["dingdangdog/cashbook"]
    end
    
    subgraph "Database Variants"
        PGSQL["PostgreSQL<br/>latest, latest-pgsql<br/>4.2.0, 4.2.0-pgsql"]
        MYSQL["MySQL<br/>latest-mysql<br/>4.2.0-mysql"]
        SQLITE["SQLite<br/>latest-sqlite<br/>4.2.0-sqlite"]
        SQLSERVER["SQL Server<br/>latest-sqlserver<br/>4.2.0-sqlserver"]
    end
    
    subgraph "Architecture Support"
        AMD64["x86_64<br/>Standard Tags"]
        ARM64["ARM64<br/>-arm64 Suffix"]
    end
    
    REPO --> PGSQL
    REPO --> MYSQL
    REPO --> SQLITE
    REPO --> SQLSERVER
    
    PGSQL --> AMD64
    PGSQL --> ARM64
    MYSQL --> AMD64
    MYSQL --> ARM64
```

### Version Matrix

| Database | x86_64 Latest | ARM64 Latest | x86_64 Versioned | ARM64 Versioned |
|----------|---------------|--------------|------------------|-----------------|
| PostgreSQL (default) | `latest` | `latest-arm64` | `4.2.0` | `4.2.0-arm64` |
| PostgreSQL (explicit) | `latest-pgsql` | `latest-arm64-pgsql` | `4.2.0-pgsql` | `4.2.0-arm64-pgsql` |
| MySQL | `latest-mysql` | `latest-arm64-mysql` | `4.2.0-mysql` | `4.2.0-arm64-mysql` |
| SQLite | `latest-sqlite` | `latest-arm64-sqlite` | `4.2.0-sqlite` | `4.2.0-arm64-sqlite` |
| SQL Server | `latest-sqlserver` | `latest-arm64-sqlserver` | `4.2.0-sqlserver` | `4.2.0-arm64-sqlserver` |

Sources: [README.md:41-53](), [.github/workflows/release-docker.yaml:1-44](), [.github/workflows/release-mysql-docker.yaml:1-47]()

## Manual Docker Deployment

For custom deployments without Docker Compose, use the following approach:

### 1. Create Network

```bash
docker network create cashbook-network
```

### 2. Start Database

```bash
docker run -d \
  --name cashbook-db \
  --network cashbook-network \
  -e POSTGRES_PASSWORD=your-password \
  -e POSTGRES_DB=cashbook \
  -v ./db:/var/lib/postgresql/data \
  postgres:17.4-alpine3.21
```

### 3. Start Application

```bash
docker run -d \
  --name cashbook-app \
  --network cashbook-network \
  -p 9090:9090 \
  -v ./data:/app/data \
  -e DATABASE_URL="postgresql://postgres:your-password@cashbook-db:5432/cashbook?schema=public" \
  -e NUXT_ADMIN_USERNAME="admin" \
  -e NUXT_ADMIN_PASSWORD="fb35e9343a1c095ce1c1d1eb6973dc570953159441c3ee315ecfefb6ed05f4cc" \
  -e NUXT_AUTH_SECRET="your-auth-secret" \
  dingdangdog/cashbook:latest
```

Sources: [Dockerfile:38-50]()

## Environment Configuration

The following environment variables control application behavior:

### Application Settings

```mermaid
graph TD
    subgraph "Environment Variables"
        APP_VERSION["NUXT_APP_VERSION<br/>Application version string"]
        DATA_PATH["NUXT_DATA_PATH<br/>Data storage directory<br/>Default: /app/data"]
        PORT_VAR["PORT<br/>Application port<br/>Default: 9090"]
    end
    
    subgraph "Authentication"
        AUTH_SECRET["NUXT_AUTH_SECRET<br/>JWT signing key<br/>Required for security"]
        ADMIN_USER["NUXT_ADMIN_USERNAME<br/>Admin login username"]
        ADMIN_PASS["NUXT_ADMIN_PASSWORD<br/>Admin password (SHA256)"]
    end
    
    subgraph "Database"
        DB_URL["DATABASE_URL<br/>Database connection string<br/>Prisma format"]
        DB_PROVIDER["DATEBASE_PROVIDER<br/>Database type<br/>postgresql, mysql, etc."]
    end
```

### Configuration Examples

**PostgreSQL (Default):**
```bash
DATABASE_URL="postgresql://postgres:password@localhost:5432/cashbook?schema=public"
DATEBASE_PROVIDER="postgresql"
```

**MySQL:**
```bash
DATABASE_URL="mysql://user:password@localhost:3306/cashbook"
DATEBASE_PROVIDER="mysql"
```

**SQLite:**
```bash
DATABASE_URL="file:./data/cashbook.db"
DATEBASE_PROVIDER="sqlite"
```

Sources: [.env:1-11](), [Dockerfile:38-50]()

## Security Configuration

### Admin Password Generation

The admin password must be SHA256 encrypted. To generate a password hash:

1. Visit `http://your-domain/admin/GetPassword` after deployment
2. Enter your desired password to get the encrypted hash
3. Update the `NUXT_ADMIN_PASSWORD` environment variable

**Default Credentials:**
- Username: `admin`
- Password: `admin123456` (hash: `fb35e93...`)

### Authentication Secret

The `NUXT_AUTH_SECRET` is used for JWT token signing. Generate a secure random string:

```bash
openssl rand -hex 32
```

**Important:** Change all default passwords and secrets before production deployment.

Sources: [Dockerfile:43-47](), [docker/docker-compose.yaml:16-18]()

## Data Persistence

Cashbook stores data in two locations that should be persisted:

### Application Data Volume

- **Container Path:** `/app/data`
- **Contents:** Receipt images, uploaded files
- **Environment Variable:** `NUXT_DATA_PATH`

### Database Volume

- **Container Path:** `/var/lib/postgresql/data` (PostgreSQL)
- **Contents:** All application data, user accounts, transactions

**Volume Mapping Example:**
```yaml
volumes:
  - ./data:/app/data          # Application files
  - ./db:/var/lib/postgresql/data  # Database files
```

Sources: [docker/docker-compose.yaml:10-11](), [docker/docker-compose.yaml:29-30](), [Dockerfile:51]()

## Verification and Next Steps

### Health Check

After deployment, verify the system is working:

1. **Application Health:** `curl http://localhost:9090`
2. **Admin Access:** Navigate to `http://localhost:9090/admin`
3. **User Registration:** Create a user account at `http://localhost:9090`
4. **Database Connection:** Check logs for Prisma connection messages

### Container Logs

Monitor application logs:
```bash
docker-compose logs -f main  # Application logs
docker-compose logs -f db    # Database logs
```

### Next Steps

Once Cashbook is running:

- Configure user registration settings in admin panel
- Set up data import from financial platforms (see [Data Import and Export](#4.2))
- Explore analytics and reporting features (see [Analytics and Reporting](#4.3))
- Configure backup procedures (see [Backup and Restore](#5.2))

Sources: [README.md:19-22](), [public/manifest.json:1-35]()

---

# Page: System Architecture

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

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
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
- [public/logo.png](public/logo.png)
- [public/manifest.json](public/manifest.json)
- [utils/common.ts](utils/common.ts)

</details>



This document describes the frontend architecture of the Cashbook application, covering the client-side structure, component organization, layout system, and user interface patterns. The frontend is built as a Nuxt.js 3 single-page application with Vue.js, Vuetify, and TailwindCSS.

For backend API architecture, see [3.2](#3.2). For authentication system details, see [6.2](#6.2).

## Architecture Overview

The Cashbook frontend follows a modern Vue.js architecture using Nuxt.js 3 as the meta-framework. The application is configured as a client-side rendered (CSR) application with Progressive Web App (PWA) capabilities.

```mermaid
graph TB
    subgraph "Nuxt.js Application"
        subgraph "Framework Layer"
            NUXT["nuxt.config.ts"]
            VITE["Vite Build System"]
            VUE["Vue.js 3 Composition API"]
        end
        
        subgraph "UI Layer"
            VUETIFY["Vuetify Material Design"]
            TAILWIND["TailwindCSS (tw- prefix)"]
            MDI["@mdi/font Icons"]
            ECHARTS["nuxt-echarts Charts"]
        end
        
        subgraph "Application Structure"
            LAYOUTS["layouts/"]
            PAGES["pages/"]
            COMPONENTS["components/"]
            UTILS["utils/"]
        end
        
        subgraph "Core Features"
            I18N["@nuxtjs/i18n"]
            PRISMA["@prisma/nuxt"]
            PWA["manifest.json"]
            AUTH["JWT Authentication"]
        end
    end
    
    NUXT --> VITE
    VITE --> VUE
    VUE --> VUETIFY
    VUE --> TAILWIND
    LAYOUTS --> PAGES
    PAGES --> COMPONENTS
    COMPONENTS --> UTILS
```

**Frontend Technology Stack**
- **Framework**: Nuxt.js 3.15.4 with Vue.js 3
- **UI Library**: Vuetify with Material Design 3
- **Styling**: TailwindCSS with `tw-` prefix
- **Icons**: Material Design Icons (@mdi/font)
- **Charts**: ECharts via nuxt-echarts
- **Internationalization**: @nuxtjs/i18n
- **Build Tool**: Vite
- **Database Client**: Prisma Client

Sources: [nuxt.config.ts:1-146](), [package.json:1-32]()

## Layout System

The application uses a dual-layout architecture to separate public user interface from administrative functions.

```mermaid
graph TD
    subgraph "Layout Architecture"
        ROOT["app.vue"]
        
        subgraph "Public Layout"
            PUBLIC["layouts/public.vue"]
            PUBHEADER["v-app-bar with Navigation"]
            PUBSIDEBAR["v-navigation-drawer"]
            PUBMAIN["v-main Content Area"]
            PUBDIALOGS["Global Dialogs"]
        end
        
        subgraph "Admin Layout" 
            ADMIN["layouts/admin.vue"]
            ADMINHEADER["Admin v-app-bar"]
            ADMINSIDEBAR["Admin v-navigation-drawer"]
            ADMINMAIN["Admin v-main"]
        end
        
        subgraph "Page Components"
            CALENDAR["pages/calendar/index.client.vue"]
            LOGIN["pages/login.vue"]
            FLOWS["pages/flows/"]
            ANALYSIS["pages/analysis/"]
            ADMINPAGES["pages/admin/"]
        end
    end
    
    ROOT --> PUBLIC
    ROOT --> ADMIN
    PUBLIC --> CALENDAR
    PUBLIC --> FLOWS
    PUBLIC --> ANALYSIS
    ADMIN --> ADMINPAGES
    LOGIN --> ROOT
    
    PUBLIC --> PUBHEADER
    PUBLIC --> PUBSIDEBAR
    PUBLIC --> PUBMAIN
    PUBLIC --> PUBDIALOGS
    
    ADMIN --> ADMINHEADER
    ADMIN --> ADMINSIDEBAR
    ADMIN --> ADMINMAIN
```

**Public Layout Features**
- **Theme Toggle**: Light/dark theme switching with localStorage persistence
- **Responsive Navigation**: Collapsible sidebar for mobile devices
- **Book Management**: Current book display and switching functionality
- **User Menu**: System settings, password change, logout options
- **Global Components**: Alert and confirm dialogs

**Admin Layout Features**
- **Administrative Navigation**: Simplified menu for system management
- **User Management**: Access to user administration
- **System Settings**: Configuration management interface

Sources: [layouts/public.vue:1-376](), [layouts/admin.vue:1-193]()

## Navigation and Menu System

The navigation system uses a hierarchical menu structure with role-based access control.

```mermaid
graph LR
    subgraph "Public Navigation Menu"
        CALENDAR_NAV["calendar (账本日历)"]
        ANALYSIS_NAV["analysis (数据分析)"]
        BUDGET_NAV["budget (预算管理)"]
        FLOWS_NAV["flows (流水管理)"]
        BOOKS_NAV["books (账本管理)"]
        TYPES_NAV["types (类型管理)"]
        DOCS_NAV["documentation (external)"]
        GITHUB_NAV["github (external)"]
    end
    
    subgraph "Admin Navigation Menu"
        WEBSITE_NAV["website (去记账)"]
        USERS_NAV["users (用户)"]
        ADMIN_BOOKS_NAV["books (账本)"]
        TYPE_RELATIONS_NAV["typeRelations (映射管理)"]
        SETTINGS_NAV["settings (系统设置)"]
        ADMIN_DOCS_NAV["documentation (external)"]
        ADMIN_GITHUB_NAV["github (external)"]
    end
    
    subgraph "Menu Item Properties"
        TITLE["title: string"]
        ICON["icon: string (mdi-*)"]
        COLOR["color: rgba()"]
        PATH["path: string"]
        CHILDREN["children?: Menu[]"]
    end
```

**Menu Configuration Structure**
```typescript
type Menu = {
  title: string;
  icon?: string;
  color?: string;
  path?: string;
  children?: Menu[];
};
```

**Navigation State Management**
- `openMenu` ref tracks current active menu item
- `miniWindow` ref determines responsive behavior
- `menuer` ref controls sidebar visibility
- `showMenuTitle` ref manages menu label display

Sources: [layouts/public.vue:43-102](), [layouts/admin.vue:19-57]()

## Theme System

The application implements a comprehensive theming system with light/dark mode support and persistent user preferences.

```mermaid
graph TD
    subgraph "Theme Configuration"
        VUETIFY_CONFIG["vuetify.vuetifyOptions.theme"]
        
        subgraph "Light Theme"
            LIGHT_COLORS["colors: primary #1976D2, secondary #26A69A, background #F5F5F5"]
        end
        
        subgraph "Dark Theme (default)"
            DARK_COLORS["colors: primary #2196F3, secondary #26A69A, background #121212"]
        end
        
        subgraph "Theme Management"
            THEME_HOOK["useTheme()"]
            THEME_VALUE["themeValue ref"]
            TOGGLE_THEME["toggleTheme()"]
            LOCAL_STORAGE["localStorage persistence"]
        end
    end
    
    VUETIFY_CONFIG --> LIGHT_COLORS
    VUETIFY_CONFIG --> DARK_COLORS
    THEME_HOOK --> TOGGLE_THEME
    TOGGLE_THEME --> LOCAL_STORAGE
    LOCAL_STORAGE --> THEME_VALUE
```

**Theme Implementation Details**
- **Default Theme**: Dark mode as specified in `nuxt.config.ts`
- **Color Palette**: Material Design 3 color scheme
- **Persistence**: Theme preference stored in localStorage
- **Responsive Toggle**: Switch component with icon indicators
- **Global Application**: Theme affects all Vuetify components

Sources: [nuxt.config.ts:92-131](), [layouts/public.vue:9-40](), [pages/login.vue:10-17]()

## Component Architecture

The frontend follows Vue.js composition API patterns with component-based architecture and reactive state management.

```mermaid
graph TB
    subgraph "Component Hierarchy"
        subgraph "Layout Components"
            V_LAYOUT["v-layout"]
            V_APP_BAR["v-app-bar"]
            V_NAV_DRAWER["v-navigation-drawer"]
            V_MAIN["v-main"]
        end
        
        subgraph "Page Components"
            CALENDAR_PAGE["CalendarPage (client-side)"]
            LOGIN_PAGE["LoginPage"]
            FLOW_PAGES["FlowPages"]
        end
        
        subgraph "Dialog Components"
            FLOW_EDIT_DIALOG["FlowEditDialog"]
            BOOK_DIALOG["DialogBookDialog"]
            CONVERT_DIALOG["DialogSetConvertDialog"]
            PASSWORD_DIALOG["DialogChangePasswordDialog"]
        end
        
        subgraph "Data Components"
            MONTH_ANALYSIS["DatasMonthAnalysis"]
            FLOW_TABLE["DatasFlowTable"]
            CHART_COMPONENTS["Chart Components (ECharts)"]
        end
        
        subgraph "Global Components"
            GLOBAL_ALERT["GlobalAlert"]
            GLOBAL_CONFIRM["GlobalConfirm"]
        end
    end
    
    V_LAYOUT --> V_APP_BAR
    V_LAYOUT --> V_NAV_DRAWER
    V_LAYOUT --> V_MAIN
    V_MAIN --> CALENDAR_PAGE
    V_MAIN --> LOGIN_PAGE
    CALENDAR_PAGE --> FLOW_EDIT_DIALOG
    CALENDAR_PAGE --> MONTH_ANALYSIS
    CALENDAR_PAGE --> FLOW_TABLE
```

**Component Communication Patterns**
- **Props/Events**: Parent-child component communication
- **Refs**: Direct component instance access
- **Reactive State**: Shared state via `ref()` and `reactive()`
- **Global Flags**: Dialog visibility management via `utils/flag`
- **Event Callbacks**: Success/error handling functions

Sources: [pages/calendar/index.client.vue:1-689](), [layouts/public.vue:345-353]()

## State Management

The application uses Vue.js composition API for state management without requiring Vuex or Pinia.

```mermaid
graph LR
    subgraph "State Management Patterns"
        subgraph "Reactive Refs"
            USER_INFO["GlobalUserInfo"]
            SYSTEM_CONFIG["SystemConfig"]
            BOOK_INFO["bookId, bookName"]
            THEME_STATE["themeValue"]
        end
        
        subgraph "Dialog Flags"
            SHOW_BOOK_DIALOG["showBookDialogFlag"]
            SHOW_CONVERT_DIALOG["showSetConvertDialog"]
            SHOW_PASSWORD_DIALOG["showChangePasswordDialog"]
            SHOW_FLOW_EDIT["showFlowEditDialog"]
        end
        
        subgraph "Component State"
            CALENDAR_EVENTS["events reactive array"]
            MONTH_COUNTS["inMonthCount, outMonthCount"]
            DIALOG_VISIBILITY["showFlowTable, monthAnalysisDialog"]
        end
        
        subgraph "Persistence"
            LOCAL_STORAGE["localStorage"]
            COOKIES["useCookie (Nuxt)"]
        end
    end
    
    USER_INFO --> LOCAL_STORAGE
    SYSTEM_CONFIG --> LOCAL_STORAGE
    BOOK_INFO --> LOCAL_STORAGE
    THEME_STATE --> LOCAL_STORAGE
    SHOW_FLOW_EDIT --> CALENDAR_EVENTS
```

**State Persistence Strategies**
- **localStorage**: Theme preferences, book selection, user preferences
- **Cookies**: Authentication tokens via Nuxt's `useCookie`
- **Session State**: Temporary component state in reactive refs
- **Global Store**: Shared application state via `utils/store`

Sources: [utils/flag:1-7](), [utils/store:1-8](), [pages/calendar/index.client.vue:247-297]()

## Authentication and Route Protection

The frontend implements JWT-based authentication with middleware protection for routes.

```mermaid
graph TD
    subgraph "Authentication Flow"
        LOGIN_FORM["Login Form (pages/login.vue)"]
        AUTH_API["POST /api/login"]
        JWT_COOKIE["Authorization Cookie"]
        
        subgraph "Route Protection"
            AUTH_MIDDLEWARE["middleware: ['auth']"]
            CHECK_SIGNIN["checkSignIn() utility"]
            REDIRECT_LOGIN["navigateTo('/login')"]
        end
        
        subgraph "User Session"
            USER_INFO_GLOBAL["GlobalUserInfo"]
            GET_USER_INFO["getUserInfo()"]
            LOGOUT_API["GET /api/logout"]
        end
    end
    
    LOGIN_FORM --> AUTH_API
    AUTH_API --> JWT_COOKIE
    JWT_COOKIE --> CHECK_SIGNIN
    CHECK_SIGNIN --> AUTH_MIDDLEWARE
    AUTH_MIDDLEWARE --> USER_INFO_GLOBAL
    USER_INFO_GLOBAL --> GET_USER_INFO
    GET_USER_INFO --> LOGOUT_API
    LOGOUT_API --> REDIRECT_LOGIN
```

**Authentication Implementation**
- **Login Process**: Form validation, API call, cookie storage
- **Route Protection**: Middleware checks for valid JWT token
- **Session Management**: Global user info reactive state
- **Logout Flow**: API call, cookie removal, navigation redirect

**Protected Routes**
```typescript
definePageMeta({
  layout: "public",
  middleware: ["auth"],
});
```

Sources: [pages/login.vue:46-55](), [utils/common.ts:6-9](), [pages/calendar/index.client.vue:231-234]()

## Progressive Web App Features

The application includes PWA capabilities for enhanced mobile experience and offline functionality.

```mermaid
graph LR
    subgraph "PWA Configuration"
        MANIFEST["public/manifest.json"]
        
        subgraph "App Metadata"
            NAME["name: 'Cashbook'"]
            SHORT_NAME["short_name: 'Cashbook'"]
            DESCRIPTION["description: 'Cashbook, 快速记账!'"]
            START_URL["start_url: '.'"]
            DISPLAY["display: 'standalone'"]
        end
        
        subgraph "Icons"
            ICON_192["192x192 PNG (any/maskable)"]
            ICON_512["512x512 PNG (any/maskable)"]
        end
        
        subgraph "Nuxt PWA Integration"
            HEAD_LINK["app.head.link rel='manifest'"]
            FAVICON["rel='icon' href='/logo.png'"]
        end
    end
    
    MANIFEST --> NAME
    MANIFEST --> ICON_192
    MANIFEST --> ICON_512
    HEAD_LINK --> MANIFEST
```

**PWA Features**
- **Standalone Display**: App-like experience when installed
- **Icon Support**: Multiple sizes with maskable variants
- **Manifest Integration**: Automatic PWA detection by browsers
- **Offline Capability**: Service worker potential (not explicitly shown in files)

Sources: [public/manifest.json:1-34](), [nuxt.config.ts:13-27]()

## Responsive Design and Mobile Support

The application implements responsive design using Vuetify breakpoints and TailwindCSS utilities.

```mermaid
graph TD
    subgraph "Responsive Design System"
        subgraph "Breakpoint Management"
            MINI_WINDOW["miniWindow ref (< 1280px)"]
            MENUER_STATE["menuer ref (sidebar visibility)"]
            WINDOW_RESIZE["window.innerWidth monitoring"]
        end
        
        subgraph "Layout Adaptations"
            SIDEBAR_COLLAPSE["Navigation drawer collapse"]
            HEADER_MOBILE["Mobile app bar adjustments"]
            BUTTON_SIZING["Responsive button sizes"]
        end
        
        subgraph "CSS Frameworks"
            VUETIFY_GRID["Vuetify Grid System"]
            TAILWIND_RESPONSIVE["TailwindCSS Breakpoints (tw-)"]
            CUSTOM_CSS["Custom responsive CSS"]
        end
    end
    
    WINDOW_RESIZE --> MINI_WINDOW
    MINI_WINDOW --> MENUER_STATE
    MENUER_STATE --> SIDEBAR_COLLAPSE
    SIDEBAR_COLLAPSE --> VUETIFY_GRID
    VUETIFY_GRID --> TAILWIND_RESPONSIVE
```

**Mobile Optimizations**
- **Navigation**: Collapsible sidebar with hamburger menu
- **Touch Targets**: Appropriate button sizes for mobile interaction
- **Calendar View**: Responsive calendar layout with mobile-specific styling
- **Dialog Management**: Mobile-appropriate dialog sizes and transitions

Sources: [layouts/public.vue:27-41](), [assets/css/calendar.css:192-242]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [components/dialog/FlowAutoDeduplicationDialog.vue](components/dialog/FlowAutoDeduplicationDialog.vue)
- [components/dialog/FlowAutoMergeDialog.vue](components/dialog/FlowAutoMergeDialog.vue)
- [prisma/migrations/20250116134313_init/migration.sql](prisma/migrations/20250116134313_init/migration.sql)
- [prisma/migrations/20250206090137_update_user_email/migration.sql](prisma/migrations/20250206090137_update_user_email/migration.sql)
- [prisma/migrations/20250209061645_add_flow_and_book/migration.sql](prisma/migrations/20250209061645_add_flow_and_book/migration.sql)
- [prisma/migrations/20250316033948_fix_budget_month/migration.sql](prisma/migrations/20250316033948_fix_budget_month/migration.sql)
- [prisma/migrations/migration_lock.toml](prisma/migrations/migration_lock.toml)
- [prisma/schema.prisma](prisma/schema.prisma)
- [server/api/entry/flow/condidate/autos.ts](server/api/entry/flow/condidate/autos.ts)
- [server/api/entry/flow/condidate/confirm.ts](server/api/entry/flow/condidate/confirm.ts)
- [server/api/entry/flow/condidate/ignore.ts](server/api/entry/flow/condidate/ignore.ts)
- [server/api/entry/flow/condidate/ignoreAll.ts](server/api/entry/flow/condidate/ignoreAll.ts)
- [server/api/entry/flow/deduplication/autos.ts](server/api/entry/flow/deduplication/autos.ts)
- [utils/flag.ts](utils/flag.ts)

</details>



This document describes the database schema used by the Cashbook application, including entity relationships, key fields, and database operations. The schema is implemented using Prisma ORM with PostgreSQL as the primary database provider.

For information about data import/export operations, see [Data Import and Export](#4.2). For details about authentication and user management, see [Authentication System](#6.2).

## Database Architecture Overview

The Cashbook application uses a relational database schema centered around financial transaction management. The database supports multi-user environments where each user can have multiple books (ledgers), and each book contains financial flows (transactions).

### Database Provider Configuration

The application uses Prisma ORM with PostgreSQL as the default provider, configured through environment variables for flexible deployment across different database systems including MySQL, SQLite, and SQL Server variants.

**Database Provider Configuration**
```mermaid
graph TB
    PRISMA["Prisma Client<br/>prisma-client-js"]
    PROVIDER["PostgreSQL<br/>DATABASE_URL"]
    MIGRATION["Migration System<br/>prisma/migrations"]
    
    PRISMA --> PROVIDER
    MIGRATION --> PROVIDER
    
    subgraph "Alternative Providers"
        MYSQL["MySQL Variant"]
        SQLITE["SQLite Variant"] 
        SQLSERVER["SQL Server Variant"]
    end
    
    PROVIDER -.-> MYSQL
    PROVIDER -.-> SQLITE
    PROVIDER -.-> SQLSERVER
```

Sources: [prisma/schema.prisma:8-12]()

## Core Entity Relationships

The database schema consists of seven main entities that work together to provide comprehensive personal finance management capabilities.

**Entity Relationship Diagram**
```mermaid
erDiagram
    SystemSetting {
        int id PK
        string title
        string description
        string version
        boolean openRegister
        datetime createDate
    }
    
    User {
        int id PK
        string username
        string password
        string name
        string email
        datetime createDate
    }
    
    Book {
        int id PK
        string bookId UK
        string bookName
        string shareKey
        int userId FK
        float budget
        datetime createDate
    }
    
    Flow {
        int id PK
        int userId FK
        string bookId FK
        string day
        string flowType
        string industryType
        string payType
        float money
        string name
        string description
        string invoice
        string origin
        string attribution
        int eliminate
    }
    
    Budget {
        int id PK
        string bookId FK
        int userId FK
        string month
        float budget
        float used
    }
    
    FixedFlow {
        int id PK
        string bookId FK
        int userId FK
        string month
        float money
        string name
        string description
        string flowType
        string industryType
        string payType
        string attribution
    }
    
    TypeRelation {
        int id PK
        int userId FK
        string bookId FK
        string source
        string target
    }
    
    User ||--o{ Book : "owns"
    User ||--o{ Flow : "creates"
    User ||--o{ Budget : "manages"
    User ||--o{ FixedFlow : "defines"
    User ||--o{ TypeRelation : "customizes"
    Book ||--o{ Flow : "contains"
    Book ||--o{ Budget : "budgets"
    Book ||--o{ FixedFlow : "schedules"
    Book ||--o{ TypeRelation : "categorizes"
```

Sources: [prisma/schema.prisma:14-93]()

## Detailed Entity Descriptions

### SystemSetting Entity

The `SystemSetting` entity stores global application configuration with a fixed primary key of `1`.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Fixed primary key (always 1) |
| `title` | String | Application title |
| `description` | String | Application description |
| `keywords` | String | SEO keywords |
| `version` | String | Application version |
| `openRegister` | Boolean | Registration open flag (default: false) |
| `createDate` | DateTime | Record creation timestamp |
| `updateBy` | DateTime | Last update timestamp |

Sources: [prisma/schema.prisma:14-23]()

### User Entity

The `User` entity manages user accounts with flexible email requirements.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Auto-increment primary key |
| `username` | String | Unique username for login |
| `password` | String | Hashed password |
| `name` | String | Optional display name |
| `email` | String | Optional email address |
| `createDate` | DateTime | Account creation timestamp |

Sources: [prisma/schema.prisma:25-33](), [prisma/migrations/20250206090137_update_user_email/migration.sql:1-6]()

### Book Entity

The `Book` entity represents individual ledgers or account books that organize financial data.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Auto-increment primary key |
| `bookId` | String | Unique book identifier |
| `bookName` | String | Human-readable book name |
| `shareKey` | String | Optional sharing key for collaboration |
| `userId` | Integer | Foreign key to User |
| `budget` | Float | Optional book-level budget |
| `createDate` | DateTime | Book creation timestamp |

Sources: [prisma/schema.prisma:35-43](), [prisma/migrations/20250209061645_add_flow_and_book/migration.sql:1-8]()

### Flow Entity (Core Transaction)

The `Flow` entity is the central component storing all financial transactions with comprehensive categorization and reconciliation features.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Auto-increment primary key |
| `userId` | Integer | Foreign key to User |
| `bookId` | String | Foreign key to Book |
| `day` | String | Transaction date |
| `flowType` | String | Transaction type: "收入", "支出", "不计收支" |
| `industryType` | String | Category (expense/income type) |
| `payType` | String | Payment/receipt method |
| `money` | Float | Transaction amount |
| `name` | String | Transaction name/description |
| `description` | String | Additional notes |
| `invoice` | String | Receipt/invoice reference |
| `origin` | String | Data source (e.g., "支付宝导入", "手动输入") |
| `attribution` | String | Transaction attribution/ownership |
| `eliminate` | Integer | Reconciliation flag: 0=未平账, 1=已平账, -1=忽略平账 |

Sources: [prisma/schema.prisma:45-60](), [prisma/migrations/20250209061645_add_flow_and_book/migration.sql:1-8]()

### Budget Entity

The `Budget` entity tracks monthly budget allocations and usage per book.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Auto-increment primary key |
| `bookId` | String | Foreign key to Book |
| `userId` | Integer | Foreign key to User |
| `month` | String | Budget month (YYYY-MM format) |
| `budget` | Float | Allocated budget amount |
| `used` | Float | Amount already spent |

Sources: [prisma/schema.prisma:62-70](), [prisma/migrations/20250316033948_fix_budget_month/migration.sql:1-3]()

### FixedFlow Entity

The `FixedFlow` entity stores recurring transaction templates for automated entry.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Auto-increment primary key |
| `bookId` | String | Foreign key to Book |
| `userId` | Integer | Foreign key to User |
| `month` | String | Applicable month |
| `money` | Float | Fixed amount |
| `name` | String | Transaction name |
| `description` | String | Transaction description |
| `flowType` | String | Transaction type |
| `industryType` | String | Category |
| `payType` | String | Payment method |
| `attribution` | String | Attribution/ownership |

Sources: [prisma/schema.prisma:72-84]()

### TypeRelation Entity

The `TypeRelation` entity manages custom category mappings for data import/conversion processes.

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Auto-increment primary key |
| `userId` | Integer | Foreign key to User |
| `bookId` | String | Foreign key to Book |
| `source` | String | Original category from import |
| `target` | String | Mapped target category |

Sources: [prisma/schema.prisma:86-92]()

## Database Operations and Patterns

### Auto-Merge (Balance Reconciliation)

The application implements automatic transaction reconciliation using the `eliminate` field in the `Flow` entity. This feature matches expense transactions with corresponding income or non-accounting transactions based on amount matching.

**Auto-Merge Query Pattern**
```mermaid
graph LR
    EXPENSE["Expense Flows<br/>flowType='支出'<br/>eliminate=0"]
    QUERY["Candidate Query<br/>money match"]
    INCOME["Income/Non-accounting<br/>flowType IN ('收入','不计收支')"]
    PAIR["Candidate Pairs<br/>{out: expense, in: income}"]
    UPDATE["Update eliminate=1<br/>flowType='不计收支'"]
    
    EXPENSE --> QUERY
    QUERY --> INCOME
    INCOME --> PAIR
    PAIR --> UPDATE
```

The auto-merge process queries for unreconciled expenses (`eliminate: 0`) and finds matching income/non-accounting transactions with identical amounts.

Sources: [server/api/entry/flow/condidate/autos.ts:10-42](), [server/api/entry/flow/condidate/confirm.ts:13-29]()

### Deduplication System

The database supports flexible duplicate detection based on configurable criteria including date, amount, name, description, flow type, industry type, and payment type.

**Deduplication Logic Flow**
```mermaid
graph TB
    FLOWS["All Flow Records<br/>ORDER BY day DESC"]
    CRITERIA["Detection Criteria<br/>configurable fields"]
    GROUP["Similarity Grouping<br/>same day + amount + criteria"]
    DUPLICATE["Duplicate Groups<br/>Array of similar records"]
    
    FLOWS --> CRITERIA
    CRITERIA --> GROUP
    GROUP --> DUPLICATE
    
    subgraph "Default Criteria"
        DAY["Day (required)"]
        MONEY["Money (required)"] 
        NAME["Name (optional)"]
        DESC["Description (optional)"]
        FLOW_TYPE["Flow Type (optional)"]
        INDUSTRY["Industry Type (optional)"]
        PAY_TYPE["Pay Type (optional)"]
    end
    
    CRITERIA --> DAY
    CRITERIA --> MONEY
    CRITERIA --> NAME
    CRITERIA --> DESC
    CRITERIA --> FLOW_TYPE
    CRITERIA --> INDUSTRY
    CRITERIA --> PAY_TYPE
```

Sources: [server/api/entry/flow/deduplication/autos.ts:10-97](), [components/dialog/FlowAutoDeduplicationDialog.vue:18-26]()

### Data Integrity and Constraints

The schema maintains data integrity through several mechanisms:

- **User Isolation**: All data entities are scoped to specific users through `userId` foreign keys
- **Book Organization**: Financial data is organized within books using `bookId` references  
- **Reconciliation States**: The `eliminate` field prevents duplicate processing in auto-merge operations
- **Flexible Email**: User email is optional to support various authentication methods

## Migration History

The database schema has evolved through several migrations to add new features:

| Migration | Description |
|-----------|-------------|
| `20250116134313_init` | Initial schema creation with core entities |
| `20250206090137_update_user_email` | Made User.email optional |
| `20250209061645_add_flow_and_book` | Added auto-merge fields (`eliminate`, `origin`, `attribution`) and Book sharing |
| `20250316033948_fix_budget_month` | Removed unique constraint on Budget.month |

The migration system uses PostgreSQL as the lock provider and maintains backward compatibility across schema changes.

Sources: [prisma/migrations/migration_lock.toml:1-3](), [prisma/migrations/20250116134313_init/migration.sql:1-80](), [prisma/migrations/20250206090137_update_user_email/migration.sql:1-6](), [prisma/migrations/20250209061645_add_flow_and_book/migration.sql:1-8](), [prisma/migrations/20250316033948_fix_budget_month/migration.sql:1-3]()

---

# Page: Core Features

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

# Page: Flow Management

# Flow Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/datas/CsvFlowTable.vue](components/datas/CsvFlowTable.vue)
- [components/dialog/FlowCustomImport.vue](components/dialog/FlowCustomImport.vue)
- [components/dialog/FlowEditDialog.vue](components/dialog/FlowEditDialog.vue)
- [pages/flows/index.client.vue](pages/flows/index.client.vue)
- [pages/types/index.client.vue](pages/types/index.client.vue)
- [public/csvtemplate.csv](public/csvtemplate.csv)
- [server/api/entry/flow/updates.ts](server/api/entry/flow/updates.ts)
- [utils/flowConvert.ts](utils/flowConvert.ts)
- [utils/model.ts](utils/model.ts)
- [utils/table.ts](utils/table.ts)

</details>



Flow Management is the core feature of the Cashbook application for managing individual financial transactions (flows). This system provides comprehensive CRUD operations, advanced filtering, batch processing, data import/export capabilities, and automated reconciliation features for personal finance tracking.

For information about data analytics and reporting based on flows, see [Analytics and Reporting](#4.3). For calendar-based flow visualization, see [Calendar Interface](#4.4). For administrative backup and restore of flow data, see [Backup and Restore](#5.2).

## Flow Data Model

The `Flow` entity represents individual financial transactions with comprehensive metadata for categorization and tracking.

```mermaid
erDiagram
    Flow {
        int id PK
        int userId FK
        string bookId FK
        string day
        string flowType
        string industryType
        string payType
        number money
        string name
        string description
        string invoice
        string origin
        string attribution
        int eliminate
    }
    
    User ||--o{ Flow : "creates"
    Book ||--o{ Flow : "contains"
    
    Flow ||--o| Receipt : "has"
```

**Core Flow Properties**

| Field | Purpose | Values |
|-------|---------|---------|
| `flowType` | Transaction type | "支出" (Expense), "收入" (Income), "不计收支" (Not counted) |
| `industryType` | Category classification | User-defined categories like "餐饮", "购物", "工资" |
| `payType` | Payment method | "支付宝", "微信", "现金", "银行卡", etc. |
| `attribution` | Flow ownership | Which person the transaction belongs to |
| `eliminate` | Auto-merge status | 0 (未平账), 1 (已平账), -1 (忽略平账) |

Sources: [utils/table.ts:32-47]()

## CRUD Operations Architecture

The flow management system implements a layered architecture for transaction operations with robust validation and error handling.

```mermaid
graph TD
    FlowEditDialog["FlowEditDialog.vue<br/>Create/Update Form"] --> API_Add["api/entry/flow/add"]
    FlowEditDialog --> API_Update["api/entry/flow/update"]
    
    FlowsIndex["flows/index.client.vue<br/>Main Interface"] --> API_Page["api/entry/flow/page"]
    FlowsIndex --> API_Delete["api/entry/flow/del"]
    FlowsIndex --> API_BatchDelete["api/entry/flow/dels"]
    FlowsIndex --> API_BatchUpdate["api/entry/flow/updates"]
    
    API_Add --> Prisma_Create["prisma.flow.create()"]
    API_Update --> Prisma_Update["prisma.flow.update()"]
    API_Delete --> Prisma_Delete["prisma.flow.delete()"]
    API_Page --> Prisma_FindMany["prisma.flow.findMany()"]
    API_BatchDelete --> Prisma_DeleteMany["prisma.flow.deleteMany()"]
    API_BatchUpdate --> Prisma_UpdateMany["prisma.flow.updateMany()"]
    
    FlowsIndex --> FlowEditDialog
    FlowsIndex --> ConfirmDialog["Confirm Dialog<br/>Delete Confirmation"]
```

**Create Operation Flow**
1. User clicks "新增" button in main interface
2. `FlowEditDialog` opens with empty form
3. Form validation using `v-form` component
4. API call to `/api/entry/flow/add` with flow data
5. Database insertion via Prisma ORM
6. Success callback refreshes main table

**Update Operation Flow**
1. User clicks edit icon for specific flow
2. `FlowEditDialog` opens pre-populated with existing data
3. Form modifications and validation
4. API call to `/api/entry/flow/update` with updated data
5. Database update via Prisma ORM

Sources: [components/dialog/FlowEditDialog.vue:283-328](), [pages/flows/index.client.vue:974-989]()

## Advanced Filtering System

The filtering system provides comprehensive search capabilities with real-time type-ahead and dynamic categorization.

```mermaid
graph LR
    SearchDrawer["v-navigation-drawer<br/>Search Panel"] --> DateFilters["Date Range Filters<br/>startDay, endDay"]
    SearchDrawer --> TypeFilters["Type Filters<br/>flowType, industryType, payType"]
    SearchDrawer --> TextFilters["Text Filters<br/>name, description, attribution"]
    
    DateFilters --> FlowQuery["FlowQuery Object"]
    TypeFilters --> FlowQuery
    TextFilters --> FlowQuery
    
    FlowQuery --> API_Page["api/entry/flow/page"]
    API_Page --> FilteredResults["Paginated Results<br/>with Totals"]
    
    TypeFilters --> IndustryTypeAPI["getIndustryType()"]
    TypeFilters --> PayTypeAPI["getPayType()"]
    
    IndustryTypeAPI --> DynamicOptions["Dynamic Type Options<br/>Based on flowType"]
    PayTypeAPI --> DynamicOptions
```

**Dynamic Type Loading**
The system dynamically loads available industry types and payment types based on the selected flow type:

- When `flowType` is "支出": loads expense categories and payment methods
- When `flowType` is "收入": loads income categories and collection methods  
- When `flowType` is unselected: loads all available types

**Filter State Management**
The `FlowQuery` class maintains all filter parameters with proper serialization for API calls:

```typescript
export class FlowQuery {
  pageNum?: number = 1;
  pageSize?: number = 20;
  startDay?: string;
  endDay?: string;
  flowType?: string;
  industryType?: string;
  payType?: string;
  name?: string;
  attribution?: string;
  description?: string;
  moneySort?: string;
}
```

Sources: [pages/flows/index.client.vue:150-328](), [utils/model.ts:73-87]()

## Batch Operations System

The system supports efficient batch operations for multiple flows with confirmation dialogs and progress tracking.

```mermaid
flowchart TD
    Selection["Flow Selection<br/>v-data-table show-select"] --> BatchButtons["Batch Action Buttons<br/>Delete, Type Change"]
    
    BatchButtons --> DeleteBatch["deleteItems()<br/>Batch Delete"]
    BatchButtons --> TypeChangeBatch["toChangeTypeBatch()<br/>Batch Type Change"]
    
    DeleteBatch --> ConfirmDelete["Confirmation Dialog<br/>with Count Display"]
    TypeChangeBatch --> TypeChangeDialog["Batch Type Change Dialog<br/>Multiple Field Updates"]
    
    ConfirmDelete --> API_BatchDel["api/entry/flow/dels<br/>Array of IDs"]
    TypeChangeDialog --> API_BatchUpdate["api/entry/flow/updates<br/>Bulk Field Updates"]
    
    API_BatchDel --> PrismaDeleteMany["prisma.flow.deleteMany()"]
    API_BatchUpdate --> PrismaUpdateMany["prisma.flow.updateMany()"]
    
    PrismaDeleteMany --> RefreshTable["doQuery()<br/>Refresh Table"]
    PrismaUpdateMany --> RefreshTable
```

**Batch Type Change Process**
The batch type change feature allows updating multiple fields simultaneously:

1. User selects multiple flows using checkboxes
2. Clicks "类型修改" button  
3. Dialog opens with fields for `flowType`, `industryType`, `payType`, `attribution`
4. Only non-empty fields are included in the update
5. Confirmation shows exactly what changes will be made
6. API call updates all selected flows with new values

**Safety Mechanisms**
- Confirmation dialogs prevent accidental operations
- Change summary shows exactly what will be modified
- Empty field validation prevents unintended updates
- Optimistic UI updates with rollback on error

Sources: [pages/flows/index.client.vue:881-972](), [server/api/entry/flow/updates.ts:1-35]()

## Data Import and Conversion System

The import system supports multiple data sources with sophisticated conversion pipelines and error handling.

```mermaid
graph TD
    ImportSources["Import Sources"] --> AlipayCSV["Alipay CSV<br/>GB2312 Encoding"]
    ImportSources --> WechatCSV["WeChat CSV<br/>UTF8 Encoding"] 
    ImportSources --> JDFinanceCSV["JD Finance CSV<br/>UTF8 Encoding"]
    ImportSources --> CustomCSV["Custom CSV<br/>User-defined Mapping"]
    ImportSources --> JSONImport["JSON Import<br/>System Backup Format"]
    ImportSources --> TemplateCSV["Template CSV<br/>Standard Format"]
    
    AlipayCSV --> AlipayConverter["alipayConvert()<br/>Type Mapping"]
    WechatCSV --> WechatConverter["wxpayConvert()<br/>Amount Parsing"]
    JDFinanceCSV --> JDConverter["jdFinanceConvert()<br/>Refund Detection"]
    CustomCSV --> CustomConverter["customConvert()<br/>Dynamic Mapping"]
    TemplateCSV --> TemplateConverter["templateConvert()<br/>Direct Mapping"]
    
    AlipayConverter --> TypeRelation["typeConvert()<br/>Category Mapping"]
    WechatConverter --> TypeRelation
    JDConverter --> TypeRelation
    
    TypeRelation --> FlowObjects["Flow Objects"]
    CustomConverter --> FlowObjects
    TemplateConverter --> FlowObjects
    
    FlowObjects --> PreviewTable["CSV Preview Table<br/>Data Validation"]
    PreviewTable --> BatchImport["Batch Import API<br/>api/entry/flow/imports"]
```

**Conversion Pipeline Details**

Each data source has specialized conversion logic:

**Alipay Conversion (`alipayConvert`)**
- Handles GB2312 encoding with TextDecoder
- Maps "交易分类" to system categories via `typeRelation`
- Combines "商品说明" and "备注" for description
- Sets payType to "支付宝"

**WeChat Conversion (`wxpayConvert`)**  
- Handles special "/" value as "不计收支"
- Parses amounts with ¥ symbol removal
- Combines transaction party, payment method, and notes

**Custom Import Workflow**
1. File format and encoding selection
2. Header row identification  
3. Field mapping configuration (CSV headers → Flow properties)
4. Data parsing with date normalization
5. Preview table with validation
6. Batch import with progress tracking

Sources: [utils/flowConvert.ts:44-129](), [components/dialog/FlowCustomImport.vue:302-459]()

## Receipt and Invoice Management

The system provides comprehensive receipt image management with thumbnail generation and fullscreen viewing.

```mermaid
graph LR
    FlowTable["Flow Data Table"] --> InvoiceColumn["Invoice Column<br/>Thumbnail Display"]
    InvoiceColumn --> ImageClick["Image Click Event<br/>openFullscreen()"]
    ImageClick --> FullscreenModal["Fullscreen Image Modal<br/>ESC Key Support"]
    
    FlowEditActions["Flow Edit Actions"] --> InvoiceEditBtn["Receipt Edit Button<br/>mdi-receipt-text-plus"]
    InvoiceEditBtn --> InvoiceEditDialog["FlowEditInvoiceDialog<br/>Upload Interface"]
    
    InvoiceEditDialog --> FileUpload["File Upload<br/>Multiple Images"]
    FileUpload --> ImageAPI["api/entry/flow/invoice/*<br/>Storage APIs"]
    ImageAPI --> FileStorage["File System Storage<br/>Thumbnail Generation"]
    
    FlowTable --> InvoiceAPI["api/entry/flow/invoice/show<br/>Image Retrieval"]
    InvoiceAPI --> InvoiceUrls["InvoiceUrls Cache<br/>Blob URL Management"]
```

**Image Processing Pipeline**
1. Image upload through file input component
2. Server-side storage with unique filename generation
3. Automatic thumbnail creation for table display
4. Full-size image preservation for detailed viewing
5. Blob URL caching for performance optimization

**User Interface Features**
- Hover effects with fullscreen icon overlay
- Multiple image support with comma-separated storage
- Keyboard navigation (ESC to close fullscreen)
- Lazy loading of image URLs on table refresh
- Fallback to default logo for missing images

Sources: [pages/flows/index.client.vue:774-818](), [pages/flows/index.client.vue:87-111]()

## Auto-merge and Deduplication Features

Advanced automation features help maintain data integrity and handle common financial reconciliation scenarios.

```mermaid
graph TD
    AutoFeatures["Automation Features"] --> AutoMerge["Auto-merge<br/>Balance Reconciliation"]
    AutoFeatures --> AutoDedup["Auto-deduplication<br/>Duplicate Detection"]
    
    AutoMerge --> MergeDialog["FlowAutoMergeDialog<br/>Configuration Interface"]
    AutoDedup --> DedupDialog["FlowAutoDeduplicationDialog<br/>Detection Rules"]
    
    MergeDialog --> MergeLogic["Balance Matching Logic<br/>Opposite Transactions"]
    DedupDialog --> DedupLogic["Similarity Detection<br/>Amount + Date + Name"]
    
    MergeLogic --> EliminateFlag["eliminate Field Update<br/>Mark as Reconciled"]
    DedupLogic --> DuplicateRemoval["Duplicate Flow Removal<br/>Keep Most Recent"]
    
    EliminateFlag --> ReconcileReport["Reconciliation Report<br/>Matched Transactions"]
    DuplicateRemoval --> DeduplicationReport["Deduplication Report<br/>Removed Duplicates"]
```

**Auto-merge Functionality**
The auto-merge feature identifies transactions that cancel each other out (e.g., loan and repayment) and marks them as reconciled using the `eliminate` field:

- `eliminate = 0`: Normal transaction (default)
- `eliminate = 1`: Reconciled/balanced transaction  
- `eliminate = -1`: Ignored from reconciliation

**Deduplication Logic**
The system detects potential duplicates based on:
- Identical or very similar amounts
- Same or adjacent dates
- Matching or similar transaction names
- Same flow type and category

**Business Value**
- Prevents double-counting of transfers between accounts
- Reduces manual reconciliation effort
- Maintains accurate financial summaries
- Handles common import scenarios from multiple sources

Sources: [pages/flows/index.client.vue:10-15](), [pages/flows/index.client.vue:846-852](), [utils/table.ts:46]()

## Performance and Pagination

The flow management system handles large datasets efficiently through server-side pagination and optimized queries.

```mermaid
graph LR
    DataTable["v-data-table-server<br/>Virtualized Rendering"] --> PaginationAPI["Pagination Parameters<br/>pageNum, pageSize, sortBy"]
    PaginationAPI --> ServerQuery["api/entry/flow/page<br/>Server-side Processing"]
    
    ServerQuery --> PrismaQuery["Prisma Query Pipeline<br/>WHERE + ORDER BY + LIMIT"]
    PrismaQuery --> ResultSet["Page<Flow> Response<br/>data + totals + pagination"]
    
    ResultSet --> TableUpdate["Table Re-render<br/>Preserve Selection State"]
    ResultSet --> SummaryChips["Financial Summary Chips<br/>totalIn, totalOut, netIncome"]
    
    TableUpdate --> ImageLoading["Lazy Image Loading<br/>getInvoiceUrl() for visible rows"]
```

**Pagination Features**
- Server-side processing for large datasets
- Configurable page sizes (default 20 items)
- Money column sorting with proper numeric handling
- Selection state preservation across page changes
- Real-time financial totals calculation

**Performance Optimizations**
- Lazy loading of receipt images only for visible rows
- Debounced search input to reduce API calls
- Virtualized table rendering for smooth scrolling
- Optimistic UI updates for better responsiveness

Sources: [pages/flows/index.client.vue:40-51](), [pages/flows/index.client.vue:758-772](), [utils/model.ts:8-17]()

---

# Page: Data Import and Export

# Data Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/datas/CsvFlowTable.vue](components/datas/CsvFlowTable.vue)
- [components/dialog/FlowCustomImport.vue](components/dialog/FlowCustomImport.vue)
- [components/dialog/FlowEditDialog.vue](components/dialog/FlowEditDialog.vue)
- [pages/flows/index.client.vue](pages/flows/index.client.vue)
- [pages/types/index.client.vue](pages/types/index.client.vue)
- [public/csvtemplate.csv](public/csvtemplate.csv)
- [server/api/entry/flow/updates.ts](server/api/entry/flow/updates.ts)
- [utils/flowConvert.ts](utils/flowConvert.ts)
- [utils/model.ts](utils/model.ts)
- [utils/table.ts](utils/table.ts)

</details>



This document covers the data import and export functionality in Cashbook, which allows users to bring financial transaction data from external sources and export their data for backup or analysis. The system supports multiple import formats including CSV files from popular Chinese payment platforms, JSON backup files, and custom CSV templates.

For information about flow management operations after import, see [Flow Management](#4.1). For system backup and restore operations, see [Backup and Restore](#5.2).

## Overview

The Cashbook application provides comprehensive data import and export capabilities designed to integrate with popular Chinese financial platforms and provide flexible data interchange options. The system supports:

- **Platform-specific CSV imports** from Alipay, WeChat Pay, and JD Finance
- **Custom CSV import** with configurable field mapping
- **JSON export/import** for full data backup and migration
- **Template-based manual entry** with downloadable CSV templates
- **Automatic data conversion** with type mapping and deduplication

## Import Architecture

```mermaid
graph TB
    subgraph "Import Sources"
        ALIPAY["alipayConvert()"]
        WECHAT["wxpayConvert()"] 
        JDFINANCE["jdFinanceConvert()"]
        TEMPLATE["templateConvert()"]
        JSON_IMP["JSON Import"]
    end
    
    subgraph "File Processing"
        XLSX["XLSX.read()"]
        ENCODING["TextDecoder('gb2312')"]
        HEADER["Header Detection"]
        DATE_PARSE["Date Parsing"]
    end
    
    subgraph "Data Conversion"
        TYPE_CONVERT["typeConvert()"]
        FIELD_MAP["targetFieldMapping"]
        FLOW_CREATE["Flow Creation"]
    end
    
    subgraph "Validation & Preview"
        CSV_TABLE["DatasCsvFlowTable"]
        PREVIEW["Data Preview"]
        VALIDATION["Data Validation"]
    end
    
    subgraph "Storage"
        FLOW_API["api/entry/flow/imports"]
        PRISMA_DB[("Prisma Database")]
    end
    
    ALIPAY --> TYPE_CONVERT
    WECHAT --> TYPE_CONVERT
    JDFINANCE --> TYPE_CONVERT
    TEMPLATE --> FIELD_MAP
    
    XLSX --> HEADER
    ENCODING --> XLSX
    HEADER --> DATE_PARSE
    DATE_PARSE --> TYPE_CONVERT
    DATE_PARSE --> FIELD_MAP
    
    TYPE_CONVERT --> FLOW_CREATE
    FIELD_MAP --> FLOW_CREATE
    FLOW_CREATE --> CSV_TABLE
    CSV_TABLE --> PREVIEW
    PREVIEW --> VALIDATION
    VALIDATION --> FLOW_API
    FLOW_API --> PRISMA_DB
    
    JSON_IMP --> FLOW_API
```

**Sources:** [pages/flows/index.client.vue:1039-1210](), [utils/flowConvert.ts:28-129](), [components/datas/CsvFlowTable.vue:100-136]()

## Platform-Specific CSV Import

### Supported Platforms

The system supports three major Chinese payment platforms, each with specific file format requirements:

| Platform | Function | Encoding | Header Row | Pay Type |
|----------|----------|----------|------------|----------|
| Alipay (支付宝) | `alipayConvert()` | GB2312 | Row 25 (index 24) | "支付宝" |
| WeChat Pay (微信) | `wxpayConvert()` | UTF-8 | Row 17 (index 16) | "微信" |
| JD Finance (京东金融) | `jdFinanceConvert()` | UTF-8 | Row 22 (index 21) | "京东金融" |

### Import Process Flow

```mermaid
graph TD
    FILE_SELECT["File Selection"] --> ENCODING_CHECK["Encoding Detection"]
    ENCODING_CHECK --> FILE_READ["FileReader.readAsArrayBuffer()"]
    FILE_READ --> XLSX_PARSE["XLSX.read()"]
    XLSX_PARSE --> HEADER_EXTRACT["Header Row Extraction"]
    HEADER_EXTRACT --> DATA_ROWS["Data Row Processing"]
    DATA_ROWS --> DATE_CONVERT["Date Format Conversion"]
    DATE_CONVERT --> PLATFORM_CONVERT["Platform-specific Conversion"]
    PLATFORM_CONVERT --> PREVIEW_TABLE["Preview in DatasCsvFlowTable"]
    PREVIEW_TABLE --> USER_CONFIRM["User Confirmation"]
    USER_CONFIRM --> BATCH_IMPORT["Batch Import API Call"]
    BATCH_IMPORT --> SUCCESS["Import Success"]
```

**Sources:** [pages/flows/index.client.vue:1076-1210](), [utils/flowConvert.ts:49-129]()

### Platform Conversion Functions

#### Alipay Conversion
The `alipayConvert()` function handles Alipay's GB2312 encoded CSV files:

- **Encoding**: Uses `TextDecoder('gb2312')` for proper Chinese character handling
- **Type Mapping**: Applies `typeConvert()` for industry type standardization
- **Description**: Combines "商品说明" and "备注" fields
- **Fixed Pay Type**: Always sets `payType` to "支付宝"

#### WeChat Pay Conversion  
The `wxpayConvert()` function processes WeChat's transaction exports:

- **Flow Type Logic**: Maps "/" entries to "不计收支" (non-accounting)
- **Amount Parsing**: Removes "¥" symbol from amount field
- **Description**: Concatenates counterparty, payment method, and remarks
- **Fixed Pay Type**: Always sets `payType` to "微信"

#### JD Finance Conversion
The `jdFinanceConvert()` function handles JD Finance exports:

- **Amount Parsing**: Uses regex to extract amount and status (e.g., refund info)
- **Description**: Includes merchant name, payment method, and remarks
- **Fixed Pay Type**: Always sets `payType` to "京东金融"

**Sources:** [utils/flowConvert.ts:49-129]()

## Custom CSV Import

### Multi-Tab Import Wizard

The custom import system uses a three-tab wizard interface implemented in `FlowCustomImportDialog`:

```mermaid
graph LR
    TAB1["Tab 1: File Info"] --> TAB2["Tab 2: Field Mapping"]
    TAB2 --> TAB3["Tab 3: Data Preview"]
    TAB3 --> IMPORT["Import Execution"]
    
    subgraph "Tab 1 Configuration"
        FILE_TYPE["fileType: csv/xlsx/xls"]
        ENCODING["fileEncoding: UTF8/GB2312"] 
        TITLE_ROW["titleRowLine: number"]
    end
    
    subgraph "Tab 2 Mapping"
        CSV_HEADERS["csvHeaders[]"]
        TARGET_FIELDS["targetFields[]"]
        FIELD_MAPPING["targetFieldMapping{}"]
    end
    
    subgraph "Tab 3 Preview"
        CUSTOM_CONVERT["customConvert()"]
        RENDER_TABLE["renderTable()"]
        DATA_VALIDATION["Data Validation"]
    end
```

**Sources:** [components/dialog/FlowCustomImport.vue:4-164]()

### Field Mapping System

The custom import allows mapping between source CSV columns and target system fields:

**Target Fields Available:**
- `day` - Transaction date
- `flowType` - Income/Expense/Non-accounting
- `industryType` - Category (expense/income type)
- `payType` - Payment method
- `money` - Amount
- `attribution` - Flow attribution
- `name` - Transaction name
- `description` - Description/remarks

**Sources:** [components/dialog/FlowCustomImport.vue:197-207]()

## JSON Import and Export

### JSON Export Process

The JSON export functionality extracts filtered flow data and packages it for download:

```mermaid
graph TB
    EXPORT_BTN["Export Button Click"] --> QUERY_FLOWS["api/entry/flow/list"]
    QUERY_FLOWS --> FILTER_APPLY["Apply Current Filters"]
    FILTER_APPLY --> DATA_FETCH["Fetch Matching Flows"]
    DATA_FETCH --> JSON_STRINGIFY["JSON.stringify()"]
    JSON_STRINGIFY --> FILE_DOWNLOAD["exportJson() - File Download"]
    FILE_DOWNLOAD --> SUCCESS["Download Complete"]
    
    NOTE["Note: Invoice images not included"]
```

The export creates a JSON file named with pattern: `{bookName}-{timestamp}.json`

**Sources:** [pages/flows/index.client.vue:991-1005]()

### JSON Import Process

JSON import handles complete flow data restoration through the `FlowJsonImportDialog` component:

- Accepts JSON files containing flow arrays
- Validates data structure before import
- Uses the same `api/entry/flow/imports` endpoint as CSV imports
- Supports full data migration between systems

**Sources:** [pages/flows/index.client.vue:408-411]()

## Template System

### CSV Template Structure

The system provides a standardized CSV template for manual data entry:

| Field | Description | Example |
|-------|-------------|---------|
| 交易时间 | Transaction Date | 2025-01-02 |
| 收/支 | Income/Expense | 收入/支出 |
| 交易分类 | Transaction Category | 餐饮 |
| 收/付款方式 | Payment Method | 微信 |
| 金额 | Amount | 28.8 |
| 流水归属 | Flow Attribution | 张三 |
| 交易对方 | Counterparty | 黄焖鸡米饭 |
| 备注 | Remarks | 晚餐吃点好的！ |

**Sources:** [public/csvtemplate.csv:1-3]()

### Template Download and Import

The template system provides:
- **Download**: Serves static CSV template from `/public/csvtemplate.csv`
- **Import**: Uses `templateConvert()` function with header row at index 0
- **Validation**: Standard validation through preview system

**Sources:** [pages/flows/index.client.vue:1007-1024]()

## Type Conversion and Mapping

### Type Relation System

The application uses a sophisticated type mapping system to standardize transaction categories across different platforms:

```mermaid
graph TB
    subgraph "Type Mapping Process"
        SOURCE_TYPE["Source Type from CSV"]
        TYPE_STORE["typeRelationStore"]
        TARGET_TYPE["Standardized Target Type"]
        FALLBACK["Original Type (if no mapping)"]
    end
    
    SOURCE_TYPE --> TYPE_STORE
    TYPE_STORE --> TARGET_TYPE
    TYPE_STORE --> FALLBACK
    
    subgraph "Platform Examples"
        ALIPAY_CAT["Alipay: '数码电器'"]
        WECHAT_CAT["WeChat: '扫二维码付款'"] 
        JD_CAT["JD: '数码电器/手机通讯'"]
        STANDARD_CAT["Standard: '数码电器'"]
    end
    
    ALIPAY_CAT --> STANDARD_CAT
    WECHAT_CAT --> STANDARD_CAT
    JD_CAT --> STANDARD_CAT
```

The `typeConvert()` function performs the mapping lookup:
- Searches `typeRelationStore` for matching source type
- Returns mapped target type if found
- Falls back to original type if no mapping exists

**Sources:** [utils/flowConvert.ts:65-70]()

## Data Processing Components

### CSV Flow Table Component

The `DatasCsvFlowTable` component provides the import preview and confirmation interface:

**Key Features:**
- Dynamic table rendering from CSV data
- Column-based data display with proper formatting
- Flow attribution assignment
- Batch import confirmation
- Success callback handling

**Sources:** [components/datas/CsvFlowTable.vue:1-189]()

### File Processing Pipeline

The file processing system handles multiple formats and encodings:

```mermaid
graph TB
    subgraph "File Input"
        FILE_INPUT["v-file-input"]
        FILE_TYPES[".csv, .xlsx, .xls"]
    end
    
    subgraph "Encoding Handling"
        UTF8["UTF-8 (Default)"]
        GB2312["GB2312 (Alipay)"]
        TEXT_DECODER["TextDecoder('gb2312')"]
    end
    
    subgraph "Parsing"
        XLSX_READ["XLSX.read()"]
        SHEET_JSON["XLSX.utils.sheet_to_json()"]
        HEADER_DETECT["Header Detection"]
    end
    
    subgraph "Data Processing"
        DATE_NORMALIZE["Date Normalization"]
        FIELD_MAP["Field Mapping"]
        FLOW_CONVERT["Flow Conversion"]
    end
    
    FILE_INPUT --> UTF8
    FILE_INPUT --> GB2312
    GB2312 --> TEXT_DECODER
    UTF8 --> XLSX_READ
    TEXT_DECODER --> XLSX_READ
    XLSX_READ --> SHEET_JSON
    SHEET_JSON --> HEADER_DETECT
    HEADER_DETECT --> DATE_NORMALIZE
    DATE_NORMALIZE --> FIELD_MAP
    FIELD_MAP --> FLOW_CONVERT
```

**Sources:** [pages/flows/index.client.vue:1087-1124](), [components/dialog/FlowCustomImport.vue:234-301]()

## API Integration

### Import Endpoint

The `api/entry/flow/imports` endpoint handles all import operations:

**Request Format:**
```typescript
{
  flows: Flow[],
  bookId: string
}
```

**Response Format:**
```typescript
{
  count: number  // Number of successfully imported flows
}
```

### Batch Operations

The import system supports batch processing for large datasets:
- Processes entire CSV files in single API calls
- Handles validation and error reporting
- Provides progress feedback through UI components
- Supports rollback on partial failures

**Sources:** [components/datas/CsvFlowTable.vue:115-136](), [components/dialog/FlowCustomImport.vue:580-602]()

## Import Workflow Integration

### User Interface Flow

The import functionality is integrated into the main flows page through a navigation drawer:

```mermaid
graph TB
    IMPORT_BTN["Import/Export Button"] --> NAV_DRAWER["Navigation Drawer"]
    NAV_DRAWER --> PLATFORM_BTNS["Platform Import Buttons"]
    NAV_DRAWER --> CUSTOM_BTN["Custom Import Button"]
    NAV_DRAWER --> JSON_BTNS["JSON Import/Export"]
    NAV_DRAWER --> TEMPLATE_BTNS["Template Download/Import"]
    
    PLATFORM_BTNS --> CSV_DIALOG["CSV Import Dialog"]
    CUSTOM_BTN --> CUSTOM_DIALOG["Custom Import Dialog"]
    JSON_BTNS --> JSON_DIALOG["JSON Import Dialog"]
    
    CSV_DIALOG --> PREVIEW["Data Preview"]
    CUSTOM_DIALOG --> MAPPING["Field Mapping"]
    PREVIEW --> CONFIRM["Confirm Import"]
    MAPPING --> CONFIRM
    CONFIRM --> SUCCESS["Import Success"]
    SUCCESS --> REFRESH["Refresh Flow List"]
```

**Sources:** [pages/flows/index.client.vue:330-383]()

### Post-Import Processing

After successful import, the system:
- Refreshes the main flow data table
- Updates summary statistics (total income/expense)
- Triggers data validation and type conversion
- Updates related analytics and calendar views

**Sources:** [pages/flows/index.client.vue:1212-1215](), [components/datas/CsvFlowTable.vue:122-125]()

---

# Page: Analytics and Reporting

# Analytics and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/charts/AttributionPie.vue](components/charts/AttributionPie.vue)
- [components/charts/IndustryTypePie.vue](components/charts/IndustryTypePie.vue)
- [components/charts/MonthBar.vue](components/charts/MonthBar.vue)
- [components/charts/PayTypePie.vue](components/charts/PayTypePie.vue)
- [components/datas/FlowTable.vue](components/datas/FlowTable.vue)
- [components/datas/MonthAnalysis.vue](components/datas/MonthAnalysis.vue)
- [pages/admin/login.client.vue](pages/admin/login.client.vue)
- [pages/analysis/index.client.vue](pages/analysis/index.client.vue)
- [server/api/entry/analytics/attribution.ts](server/api/entry/analytics/attribution.ts)
- [server/api/entry/analytics/daily.ts](server/api/entry/analytics/daily.ts)
- [server/api/entry/analytics/industryType.ts](server/api/entry/analytics/industryType.ts)
- [server/api/entry/analytics/month.ts](server/api/entry/analytics/month.ts)
- [server/api/entry/analytics/monthAnalysis.ts](server/api/entry/analytics/monthAnalysis.ts)
- [server/api/entry/analytics/payType.ts](server/api/entry/analytics/payType.ts)
- [server/api/entry/flow/all.ts](server/api/entry/flow/all.ts)
- [server/api/entry/flow/getAttributions.ts](server/api/entry/flow/getAttributions.ts)
- [server/api/entry/flow/getNames.ts](server/api/entry/flow/getNames.ts)

</details>



This document covers the analytics and reporting system of the Cashbook application, which provides comprehensive financial data visualization and analysis capabilities. The system enables users to analyze their financial transactions through various chart types, time-based reports, and interactive data exploration.

For information about managing the underlying transaction data, see [Flow Management](#4.1). For data import/export functionality, see [Data Import and Export](#4.2).

## System Overview

The analytics system consists of multiple chart components, server-side data aggregation APIs, and interactive reporting features. It processes financial flow data to generate insights across different dimensions including payment methods, expense categories, time periods, and transaction attribution.

```mermaid
graph TD
    AnalysisPage["pages/analysis/index.client.vue"] --> ChartComponents["Chart Components"]
    ChartComponents --> AttributionPie["AttributionPie.vue"]
    ChartComponents --> PayTypePie["PayTypePie.vue"] 
    ChartComponents --> IndustryTypePie["IndustryTypePie.vue"]
    ChartComponents --> MonthBar["MonthBar.vue"]
    ChartComponents --> DailyLineChart["DailyLineChart.vue"]
    
    ChartComponents --> AnalyticsAPI["Analytics API Endpoints"]
    AnalyticsAPI --> AttributionAPI["api/entry/analytics/attribution"]
    AnalyticsAPI --> PayTypeAPI["api/entry/analytics/payType"]
    AnalyticsAPI --> IndustryTypeAPI["api/entry/analytics/industryType"]
    AnalyticsAPI --> MonthAPI["api/entry/analytics/month"]
    AnalyticsAPI --> DailyAPI["api/entry/analytics/daily"]
    AnalyticsAPI --> MonthAnalysisAPI["api/entry/analytics/monthAnalysis"]
    
    AnalyticsAPI --> PrismaDB[("Prisma ORM\nFlow Table")]
    
    ChartComponents --> FlowTable["DatasFlowTable.vue"]
    MonthAnalysisAPI --> MonthAnalysisComponent["MonthAnalysis.vue"]
```

**Analytics System Architecture**
Sources: [pages/analysis/index.client.vue:1-134](), [components/charts/AttributionPie.vue:1-306](), [server/api/entry/analytics/monthAnalysis.ts:1-149]()

## Chart Components

The system provides five primary chart types, each implemented as Vue components using ECharts for visualization:

| Chart Type | Component | Purpose | Data Source |
|------------|-----------|---------|-------------|
| Attribution Pie | `AttributionPie.vue` | Flow responsibility/attribution analysis | `/api/entry/analytics/attribution` |
| Payment Type Pie | `PayTypePie.vue` | Payment method distribution | `/api/entry/analytics/payType` |
| Industry Type Pie | `IndustryTypePie.vue` | Expense category breakdown | `/api/entry/analytics/industryType` |
| Monthly Bar | `MonthBar.vue` | Monthly income/expense trends | `/api/entry/analytics/month` |
| Daily Line | `DailyLineChart.vue` | Daily transaction patterns | `/api/entry/analytics/daily` |

### Common Chart Features

All chart components share these standardized features:

- **Time Range Filtering**: Start/end date selection via `VDateInput` components
- **Flow Type Selection**: Filter by income (`收入`), expense (`支出`), or non-accounting (`不计收支`) transactions
- **Interactive Drill-down**: Click chart segments to view detailed transaction tables
- **Responsive Design**: Automatic layout adjustment for mobile devices
- **Theme Support**: Dark/light theme compatibility

```mermaid
graph LR
    ChartParam["CommonChartQuery"] --> StartDay["startDay"]
    ChartParam --> EndDay["endDay"] 
    ChartParam --> FlowType["flowType"]
    
    ChartParam --> DoQuery["doQuery()"]
    DoQuery --> API["Analytics API"]
    API --> ECharts["ECharts Rendering"]
    
    ECharts --> ClickEvent["Chart Click Event"]
    ClickEvent --> FlowTableDialog["Flow Table Dialog"]
    FlowTableDialog --> DatasFlowTable["DatasFlowTable.vue"]
```

**Chart Component Interaction Flow**
Sources: [components/charts/AttributionPie.vue:104-134](), [components/charts/PayTypePie.vue:217-275](), [components/charts/IndustryTypePie.vue:222-275]()

### Attribution Pie Chart

Analyzes transaction responsibility/attribution, showing who is responsible for different flows.

- **API Endpoint**: `POST /api/entry/analytics/attribution`
- **Key Fields**: `attribution`, aggregated by `flowType`
- **Data Processing**: Groups flows by `attribution` field, handles null values as "未知" (Unknown)

Sources: [components/charts/AttributionPie.vue:217-271](), [server/api/entry/analytics/attribution.ts:1-98]()

### Payment Type Pie Chart

Visualizes distribution of payment methods used for transactions.

- **API Endpoint**: `POST /api/entry/analytics/payType`
- **Key Fields**: `payType`, aggregated by `flowType`
- **Data Processing**: Groups flows by `payType` field, sorting by transaction amount

Sources: [components/charts/PayTypePie.vue:217-270](), [server/api/entry/analytics/payType.ts:1-98]()

### Industry Type Pie Chart

Shows breakdown of expense/income categories.

- **API Endpoint**: `POST /api/entry/analytics/industryType`
- **Key Fields**: `industryType`, aggregated by `flowType`
- **Data Processing**: Categories expenses/income by industry type, enables drill-down to specific transactions

Sources: [components/charts/IndustryTypePie.vue:222-272](), [server/api/entry/analytics/industryType.ts:1-99]()

## Data Aggregation APIs

The server-side analytics APIs use Prisma ORM to aggregate flow data across different dimensions:

### Monthly Analysis API

Provides comprehensive monthly statistics including maximum transactions, category analysis, and totals.

**Endpoint**: `POST /api/entry/analytics/monthAnalysis`

**Response Structure**:
```typescript
{
  month: string,
  inSum: number,      // Total income
  outSum: number,     // Total expenses  
  zeroSum: number,    // Non-accounting total
  maxInType: string,  // Highest income category
  maxInTypeSum: number,
  maxOutType: string, // Highest expense category
  maxOutTypeSum: number,
  maxIn: Flow,        // Largest single income
  maxOut: Flow,       // Largest single expense
  maxZero: Flow       // Largest single non-accounting
}
```

The API performs multiple aggregation queries:
1. Monthly totals by `flowType` using `groupBy`
2. Highest income/expense categories using `groupBy` with `orderBy`
3. Maximum single transactions using `findFirst` with `orderBy`

Sources: [server/api/entry/analytics/monthAnalysis.ts:1-149]()

### Time-based Aggregation APIs

Both daily and monthly aggregation APIs follow similar patterns:

```mermaid
graph TD
    FlowData[("Flow Table")] --> GroupBy["prisma.flow.groupBy()"]
    GroupBy --> ByTimeAndType["by: ['day'/'month', 'flowType']"]
    ByTimeAndType --> Sum["_sum: { money: true }"]
    Sum --> Transform["Data Transformation"]
    Transform --> Result["{ type, inSum, outSum, zeroSum }[]"]
    
    WhereClause["Where Conditions"] --> GroupBy
    WhereClause --> BookId["bookId filter"]
    WhereClause --> DateRange["startDay/endDay filter"]
    WhereClause --> FlowTypeFilter["flowType filter"]
```

**Data Aggregation Pattern**
Sources: [server/api/entry/analytics/daily.ts:20-84](), [server/api/entry/analytics/month.ts:36-88]()

## Interactive Features

### Drill-down Functionality

All chart components support interactive drill-down to view underlying transaction data:

1. **Chart Click Events**: Handled by ECharts event listeners
2. **Query Parameter Construction**: Creates `FlowQuery` with relevant filters
3. **Modal Dialog Display**: Shows `DatasFlowTable` component in `v-dialog`
4. **Filtered Data**: Table displays only transactions matching chart segment

```typescript
// Example click handler from AttributionPie.vue
attributionChart.on("click", function (param) {
  query.value = { ...chartParam.value, attribution: param.name };
  showFlowTable.value = true;
});
```

Sources: [components/charts/AttributionPie.vue:293-296](), [components/charts/PayTypePie.vue:293-296]()

### Flow Table Component

The `DatasFlowTable` component provides detailed transaction listings with:

- **Server-side Pagination**: Uses `v-data-table-server` with `@update:options`
- **Dynamic Filtering**: Accepts query parameters for precise data filtering
- **Summary Statistics**: Shows totals for income, expenses, and non-accounting transactions
- **Responsive Design**: Adjustable table height based on screen size

Sources: [components/datas/FlowTable.vue:1-238]()

## Monthly Analysis Reports

The monthly analysis system provides detailed insights beyond basic charts:

### MonthAnalysis Component

Displays comprehensive monthly statistics in categorized sections:

- **Income Analysis**: Total income, highest income category, largest single income
- **Expense Analysis**: Total expenses, highest expense category, largest single expense  
- **Non-accounting Transactions**: Transactions that don't affect income/expense calculations

The component uses conditional rendering to show/hide sections based on data availability:

```vue
<div v-show="monthData?.maxIn && monthData.maxIn?.money && monthData.maxIn.money > 0">
  <!-- Income analysis section -->
</div>
```

Sources: [components/datas/MonthAnalysis.vue:1-119]()

## Integration Points

### Flow Management Integration

The analytics system integrates tightly with the Flow management system:

- **Data Source**: All analytics draw from the same `Flow` table managed by Flow APIs
- **Real-time Updates**: Chart data refreshes when underlying flow data changes
- **Consistent Filtering**: Uses same query parameters and filters as Flow management
- **Shared Components**: Reuses `DatasFlowTable` for detailed data display

### Calendar Interface Integration

Analytics data is also consumed by the calendar interface for daily/monthly summaries, maintaining consistency across different views of the same underlying data.

Sources: [server/api/entry/flow/all.ts:1-12](), [server/api/entry/flow/getAttributions.ts:1-33](), [server/api/entry/flow/getNames.ts:1-35]()

---

# Page: Calendar Interface

# Calendar Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/css/calendar.css](assets/css/calendar.css)
- [layouts/admin.vue](layouts/admin.vue)
- [layouts/public.vue](layouts/public.vue)
- [nuxt.config.ts](nuxt.config.ts)
- [pages/calendar/index.client.vue](pages/calendar/index.client.vue)
- [pages/login.vue](pages/login.vue)
- [public/logo.png](public/logo.png)
- [utils/common.ts](utils/common.ts)

</details>



The Calendar Interface provides a monthly view of financial transactions with interactive features for viewing, analyzing, and adding new financial flows. This system serves as the primary dashboard for users to visualize their daily financial activity and access transaction management features.

For detailed information about transaction management, see [Flow Management](#4.1). For analytics and reporting features accessed through the calendar, see [Analytics and Reporting](#4.3).

## System Overview

The calendar interface is implemented as a client-side Vue component that integrates with the core flow management system to provide a visual representation of daily financial activity. It combines data visualization, user interaction, and transaction management in a unified interface.

```mermaid
graph TB
    subgraph "Calendar Interface System"
        CalendarPage["pages/calendar/index.client.vue"]
        CalendarCSS["assets/css/calendar.css"]
        PublicLayout["layouts/public.vue"]
    end
    
    subgraph "Core Components"
        VCalendar["VCalendar Component"]
        SummaryCards["Summary Cards"]
        NavigationControls["Navigation Controls"]
        EventDisplay["Event Display System"]
    end
    
    subgraph "Data Management"
        DailyAPI["daily() API Function"]
        EventManager["Calendar Events Manager"]
        FlowData["Flow Data Processing"]
    end
    
    subgraph "Dialog Systems"
        FlowEditDialog["FlowEditDialog"]
        MonthAnalysis["DatasMonthAnalysis"]
        FlowTable["DatasFlowTable"]
    end
    
    CalendarPage --> VCalendar
    CalendarPage --> SummaryCards
    CalendarPage --> NavigationControls
    CalendarPage --> EventDisplay
    
    CalendarPage --> DailyAPI
    CalendarPage --> EventManager
    CalendarPage --> FlowData
    
    CalendarPage --> FlowEditDialog
    CalendarPage --> MonthAnalysis
    CalendarPage --> FlowTable
    
    PublicLayout --> CalendarPage
    CalendarCSS --> CalendarPage
```

Sources: [pages/calendar/index.client.vue:1-538](), [layouts/public.vue:55-58](), [assets/css/calendar.css:1-249]()

## Core Architecture

The calendar system is built around the Vuetify `VCalendar` component with custom event handling and data management layers.

### Component Structure

```mermaid
graph TB
    subgraph "Calendar Component Architecture"
        MainContainer["calendar-container"]
        CalendarMain["calendar-main"]
        VCalendarComponent["v-calendar"]
        
        subgraph "Header Section"
            CalendarHeader["calendar-header"]
            SummarySection["calendar-summary"]
            ActionsSection["calendar-actions"]
            NavigationSection["calendar-navigation"]
        end
        
        subgraph "Event System"
            EventSlot["v-slot:event"]
            AddFlowButton["add-flow-button"]
            EventChips["calendar-event-chip"]
        end
        
        subgraph "Dialog Modals"
            MonthAnalysisDialog["monthAnalysisDialog"]
            FlowTableDialog["showFlowTable"]
            FlowEditModal["showFlowEditDialog"]
        end
    end
    
    MainContainer --> CalendarMain
    CalendarMain --> VCalendarComponent
    CalendarMain --> CalendarHeader
    
    CalendarHeader --> SummarySection
    CalendarHeader --> ActionsSection
    CalendarHeader --> NavigationSection
    
    VCalendarComponent --> EventSlot
    EventSlot --> AddFlowButton
    EventSlot --> EventChips
    
    CalendarMain --> MonthAnalysisDialog
    CalendarMain --> FlowTableDialog
    CalendarMain --> FlowEditModal
```

Sources: [pages/calendar/index.client.vue:2-228](), [assets/css/calendar.css:3-17]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Data Sources"
        DailyAPI["daily() API"]
        LocalStorage["localStorage"]
        FlowQuery["FlowQuery Interface"]
    end
    
    subgraph "Data Processing"
        InitQuery["initQuery()"]
        DataConverter["Data Converter"]
        EventBuilder["Event Builder"]
    end
    
    subgraph "State Management" 
        OutMonthCount["outMonthCount"]
        InMonthCount["inMonthCount"]
        OutDayCount["outDayCount"]
        InDayCount["inDayCount"]
        EventsArray["events[]"]
    end
    
    subgraph "UI Components"
        SummaryDisplay["Summary Cards"]
        CalendarEvents["Calendar Events"]
        MonthNavigation["Month Navigation"]
    end
    
    DailyAPI --> InitQuery
    LocalStorage --> InitQuery
    FlowQuery --> InitQuery
    
    InitQuery --> DataConverter
    DataConverter --> EventBuilder
    
    EventBuilder --> OutMonthCount
    EventBuilder --> InMonthCount
    EventBuilder --> OutDayCount
    EventBuilder --> InDayCount
    EventBuilder --> EventsArray
    
    OutMonthCount --> SummaryDisplay
    InMonthCount --> SummaryDisplay
    EventsArray --> CalendarEvents
    EventsArray --> MonthNavigation
```

Sources: [pages/calendar/index.client.vue:243-443](), [pages/calendar/index.client.vue:386-443]()

## Key Components

### Calendar Event System

The calendar uses a custom event system built on top of Vuetify's `VCalendar` component:

```typescript
interface CalendarDate {
  title: string;
  type: string; // "data" or "button"
  day: string;
  start: Date;
  end: Date;
  color: string;
  allDay: boolean;
  out: boolean;
  money: number;
}
```

**Event Types:**
- `"button"`: Add flow buttons displayed on each day
- `"data"`: Transaction summary chips showing income/expense amounts

Sources: [pages/calendar/index.client.vue:374-385]()

### Summary Cards

The summary section displays monthly financial totals with interactive elements:

| Component | Function | Data Source |
|-----------|----------|-------------|
| `getInMonth()` | Calculate monthly income | `inMonthCount[month]` |
| `getOutMonth()` | Calculate monthly expense | `outMonthCount[month]` |
| Balance Calculation | `getInMonth() - getOutMonth()` | Computed from above |

Sources: [pages/calendar/index.client.vue:254-267](), [pages/calendar/index.client.vue:15-86]()

### Navigation System

Month navigation is controlled by the `changeDate()` function:

```typescript
const changeDate = (value: any) => {
  if (value == "prev-month") {
    nowDate.value.setMonth(nowDate.value.getMonth() - 1);
  } else if (value == "next-month") {
    nowDate.value.setMonth(nowDate.value.getMonth() + 1);
  }
  // Update calendar state
  nowMonth.value = nowDate.value.getMonth();
  nowYear.value = nowDate.value.getFullYear();
  initDailyButton();
};
```

Sources: [pages/calendar/index.client.vue:304-315](), [pages/calendar/index.client.vue:104-125]()

## Data Management

### API Integration

The calendar fetches daily transaction summaries using the `daily()` API function:

```typescript
const doQuery = async (param: CommonChartQuery) => {
  return await daily(param);
};
```

The API returns daily aggregated data that is processed into monthly and daily counters for display.

Sources: [pages/calendar/index.client.vue:243-245](), [pages/calendar/index.client.vue:392-443]()

### Event Management

Calendar events are managed through the reactive `events` array, with two main functions:

1. **`initDailyButton()`**: Creates add-flow buttons for each day of the month
2. **`initQuery()`**: Processes API data into displayable events

Sources: [pages/calendar/index.client.vue:317-342](), [pages/calendar/index.client.vue:386-443]()

## Interactive Features

### Day Click Handling

The `clickDay()` function handles clicks on calendar events and summary cards:

```typescript
const clickDay = (day: string | any, flowType?: string) => {
  // Set date range for query
  if (day == "") {
    // Month view - set full month range
  } else {
    // Day view - set single day
    query.value.startDay = day;
    query.value.endDay = day;
  }
  // Filter by flow type if specified
  if (flowType) {
    query.value.flowType = flowType;
  }
  // Open flow table dialog
  showFlowTable.value = true;
};
```

Sources: [pages/calendar/index.client.vue:275-296]()

### Flow Creation

Users can add new transactions directly from the calendar using the `addFlow()` function:

```typescript
const addFlow = (day: any) => {
  addFlowItem.value.day = day.isoDate;
  showFlowEditDialog.value = true;
};
```

The `addFlowSuccess()` callback updates the calendar display in real-time when new flows are added.

Sources: [pages/calendar/index.client.vue:491-495](), [pages/calendar/index.client.vue:497-537]()

### Monthly Analysis

The calendar provides access to detailed monthly analysis through the `showMonthAnalysis()` function, which opens a dialog with comprehensive monthly financial data.

Sources: [pages/calendar/index.client.vue:464-488](), [pages/calendar/index.client.vue:166-192]()

## Styling and Responsive Design

### CSS Architecture

The calendar styling is organized into several key areas:

| CSS Class | Purpose | Responsive Behavior |
|-----------|---------|-------------------|
| `.calendar-container` | Main container | Full width on all devices |
| `.calendar-header` | Header layout | Stacks vertically on mobile |
| `.calendar-event-chip` | Transaction chips | Smaller font on mobile |
| `.v-calendar-weekly__day` | Day cells | Reduced height on mobile |

Sources: [assets/css/calendar.css:3-249]()

### Responsive Breakpoints

The system includes mobile-specific styles starting at `@media (max-width: 960px)`:

- Header sections stack vertically
- Smaller font sizes for day labels and event chips
- Reduced day cell heights
- Centered navigation controls

Sources: [assets/css/calendar.css:192-242]()

## Integration Points

### Navigation Menu

The calendar is accessible through the main navigation menu as "账本日历" (Account Calendar):

```vue
{
  title: "账本日历",
  path: "calendar",
  icon: "mdi-calendar-month",
  color: "rgba(8,155,229,0.8)",
}
```

Sources: [layouts/public.vue:54-59]()

### Authentication

The calendar page requires authentication through the `auth` middleware and uses the `public` layout.

Sources: [pages/calendar/index.client.vue:231-234]()

### Chart Integration

The system integrates with ECharts for data visualization through the monthly analysis feature, utilizing the chart configuration defined in the Nuxt configuration.

Sources: [nuxt.config.ts:74-86]()

---

# Page: Administration

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pages/admin/login.client.vue](pages/admin/login.client.vue)
- [pages/admin/settings/index.client.vue](pages/admin/settings/index.client.vue)
- [pages/analysis/index.client.vue](pages/analysis/index.client.vue)
- [server/api/admin/entry/settings/export.ts](server/api/admin/entry/settings/export.ts)
- [server/api/admin/entry/settings/exportImg.ts](server/api/admin/entry/settings/exportImg.ts)
- [server/api/admin/entry/settings/import.ts](server/api/admin/entry/settings/import.ts)
- [server/api/admin/entry/settings/importImg.ts](server/api/admin/entry/settings/importImg.ts)
- [server/api/entry/analytics/attribution.ts](server/api/entry/analytics/attribution.ts)
- [server/api/entry/analytics/daily.ts](server/api/entry/analytics/daily.ts)
- [server/api/entry/analytics/industryType.ts](server/api/entry/analytics/industryType.ts)
- [server/api/entry/analytics/month.ts](server/api/entry/analytics/month.ts)
- [server/api/entry/analytics/monthAnalysis.ts](server/api/entry/analytics/monthAnalysis.ts)
- [server/api/entry/analytics/payType.ts](server/api/entry/analytics/payType.ts)
- [server/api/entry/flow/all.ts](server/api/entry/flow/all.ts)
- [server/api/entry/flow/getAttributions.ts](server/api/entry/flow/getAttributions.ts)
- [server/api/entry/flow/getNames.ts](server/api/entry/flow/getNames.ts)

</details>



This document covers the administrative features of the Cashbook application, including system management, configuration, and data backup/restore operations. The administration system provides tools for managing system settings, user access controls, and comprehensive data management capabilities.

For user authentication and session management details, see [Authentication System](#6.2). For general system backup strategies beyond administrative tools, see [Backup and Restore](#5.2).

## Administrative System Overview

The Cashbook administration system provides a secure interface for system-level operations, separate from regular user functionality. The admin interface uses a dedicated layout and authentication system with specialized middleware protection.

### Admin Authentication Flow

```mermaid
graph TD
    LOGIN["/admin/login"]
    MIDDLEWARE["admin middleware"]
    ADMIN_LAYOUT["admin layout"]
    ADMIN_PAGES["Admin Pages"]
    COOKIE["Admin Cookie"]
    
    LOGIN --> MIDDLEWARE
    MIDDLEWARE --> ADMIN_LAYOUT
    ADMIN_LAYOUT --> ADMIN_PAGES
    LOGIN --> COOKIE
    COOKIE --> MIDDLEWARE
    
    ADMIN_PAGES --> SETTINGS["/admin/settings"]
    ADMIN_PAGES --> OTHER["Other Admin Routes"]
```

Sources: [pages/admin/login.client.vue:1-126](), [pages/admin/settings/index.client.vue:1-267]()

The admin system uses a cookie-based session mechanism where successful login sets an `Admin` cookie that grants access to protected administrative routes. The `admin` middleware validates this cookie before allowing access to administrative functionality.

### Administrative Interface Structure

```mermaid
graph TB
    subgraph "Admin Routes"
        LOGIN_PAGE["/admin/login<br/>AdminLogin component"]
        SETTINGS_PAGE["/admin/settings<br/>Settings Management"]
    end
    
    subgraph "Admin API Endpoints"
        LOGIN_API["api/admin/login<br/>Authentication"]
        SETTINGS_GET["api/admin/entry/settings/get<br/>Get Config"]
        SETTINGS_UPDATE["api/admin/entry/settings/update<br/>Update Config"]
        EXPORT_DATA["api/admin/entry/settings/export<br/>Data Export"]
        IMPORT_DATA["api/admin/entry/settings/import<br/>Data Import"]
        EXPORT_IMG["api/admin/entry/settings/exportImg<br/>Image Export"]
        IMPORT_IMG["api/admin/entry/settings/importImg<br/>Image Import"]
    end
    
    LOGIN_PAGE --> LOGIN_API
    SETTINGS_PAGE --> SETTINGS_GET
    SETTINGS_PAGE --> SETTINGS_UPDATE
    SETTINGS_PAGE --> EXPORT_DATA
    SETTINGS_PAGE --> IMPORT_DATA
    SETTINGS_PAGE --> EXPORT_IMG
    SETTINGS_PAGE --> IMPORT_IMG
```

Sources: [pages/admin/login.client.vue:75-86](), [pages/admin/settings/index.client.vue:14-25](), [server/api/admin/entry/settings/export.ts:1-37](), [server/api/admin/entry/settings/import.ts:1-159]()

## System Settings Management

The system settings interface provides configuration management for core application parameters stored in the `SystemSetting` database table.

### Configuration Parameters

| Setting | Type | Description |
|---------|------|-------------|
| `title` | string | Site name displayed in UI |
| `description` | string | Site description for metadata |
| `keywords` | string | Site keywords for SEO |
| `openRegister` | boolean | Controls user registration availability |
| `version` | string | System version (auto-managed) |
| `updateBy` | timestamp | Last modification time |

Sources: [pages/admin/settings/index.client.vue:149-188]()

### Settings Management Workflow

```mermaid
sequenceDiagram
    participant UI as "Admin UI"
    participant API as "Settings API"
    participant DB as "SystemSetting Table"
    
    UI->>API: GET api/admin/entry/settings/get
    API->>DB: prisma.systemSetting.findFirst()
    DB-->>API: Current settings
    API-->>UI: Settings object
    
    UI->>UI: User modifies settings
    UI->>API: POST api/admin/entry/settings/update
    API->>DB: prisma.systemSetting.update()
    DB-->>API: Updated settings
    API-->>UI: Success response
```

Sources: [pages/admin/settings/index.client.vue:14-25]()

The settings management uses reactive Vue components with two-way data binding to the `settings` ref object, allowing real-time form updates before submission.

## Backup and Restore System  

The administration interface provides comprehensive backup and restore capabilities for both application data and associated images.

### Data Backup Architecture

```mermaid
graph TD
    subgraph "Export Operations"
        EXPORT_BTN["Export Button"]
        EXPORT_API["api/admin/entry/settings/export"]
        TABLE_QUERY["Table Data Queries"]
        JSON_FILE["JSON Backup File"]
    end
    
    subgraph "Import Operations"  
        IMPORT_BTN["Import Button"]
        FILE_SELECT["File Selection Dialog"]
        IMPORT_API["api/admin/entry/settings/import"]
        TRUNCATE_TABLES["TRUNCATE Operations"]
        INSERT_DATA["Batch INSERT Operations"]
    end
    
    subgraph "Database Tables"
        MIGRATIONS["_prisma_migrations"]
        SYSTEM["SystemSetting"]
        USER["User"]
        BOOK["Book"]
        FLOW["Flow"]
        BUDGET["Budget"]
        FIXED["FixedFlow"]
        TYPE_REL["TypeRelation"]
    end
    
    EXPORT_BTN --> EXPORT_API
    EXPORT_API --> TABLE_QUERY
    TABLE_QUERY --> MIGRATIONS
    TABLE_QUERY --> SYSTEM
    TABLE_QUERY --> USER
    TABLE_QUERY --> BOOK
    TABLE_QUERY --> FLOW
    TABLE_QUERY --> BUDGET
    TABLE_QUERY --> FIXED
    TABLE_QUERY --> TYPE_REL
    TABLE_QUERY --> JSON_FILE
    
    IMPORT_BTN --> FILE_SELECT
    FILE_SELECT --> IMPORT_API
    IMPORT_API --> TRUNCATE_TABLES
    TRUNCATE_TABLES --> INSERT_DATA
```

Sources: [server/api/admin/entry/settings/export.ts:5-14](), [server/api/admin/entry/settings/import.ts:40-52]()

### Data Export Process

The export functionality queries all system tables and packages the results into a JSON backup file:

```mermaid
sequenceDiagram
    participant UI as "Admin Interface"
    participant API as "Export API"
    participant DB as "Database"
    participant FILE as "JSON File"
    
    UI->>API: GET api/admin/entry/settings/export
    loop For each table
        API->>DB: SELECT * FROM "tableName"
        DB-->>API: Table data
    end
    API->>API: Aggregate all table data
    API-->>UI: Complete data object
    UI->>FILE: Download JSON file
```

Sources: [server/api/admin/entry/settings/export.ts:25-32](), [pages/admin/settings/index.client.vue:30-43]()

The export creates a timestamped filename using the pattern `Cashbook-backup-{timestamp}.json` and triggers a browser download.

### Data Import Process

The import process performs a complete database restoration from a JSON backup file:

```mermaid
sequenceDiagram
    participant UI as "Admin Interface"
    participant API as "Import API"
    participant DB as "Database"
    
    UI->>UI: File selection dialog
    UI->>API: POST multipart file to api/admin/entry/settings/import
    API->>API: Parse JSON content
    API->>DB: BEGIN TRANSACTION
    loop For each table
        API->>DB: TRUNCATE TABLE "tableName" RESTART IDENTITY CASCADE
        loop For each record
            API->>DB: INSERT INTO "tableName" VALUES (...)
        end
        API->>DB: UPDATE sequence if exists
    end
    API->>DB: COMMIT TRANSACTION
    API-->>UI: Import statistics
```

Sources: [server/api/admin/entry/settings/import.ts:39-125](), [pages/admin/settings/index.client.vue:46-74]()

Critical import features include:
- **Transaction Safety**: All operations wrapped in Prisma transaction
- **Identity Preservation**: Uses `RESTART IDENTITY CASCADE` to maintain primary key sequences
- **Version Protection**: Preserves current system version during import
- **Error Handling**: Comprehensive error tracking with detailed statistics

### Image Backup System

The image backup system handles receipt and invoice images stored in the file system:

```mermaid
graph LR
    subgraph "Image Export"
        EXPORT_IMG_BTN["Export Images"]
        READ_DIR["fs.readdir(invoicePath)"]
        ZIP_CREATE["JSZip.create()"]
        ZIP_FILE["images.zip download"]
    end
    
    subgraph "Image Import"
        IMPORT_IMG_BTN["Import Images"]
        ZIP_UPLOAD["ZIP file upload"]
        ZIP_EXTRACT["JSZip.loadAsync()"]
        FILE_WRITE["fs.writeFile()"]
    end
    
    subgraph "File System"
        IMG_DIR["dataPath/images/"]
        IMG_FILES["Image Files"]
        IMG_INFO["image_info.json"]
    end
    
    EXPORT_IMG_BTN --> READ_DIR
    READ_DIR --> IMG_DIR
    IMG_DIR --> ZIP_CREATE
    ZIP_CREATE --> IMG_INFO
    ZIP_CREATE --> ZIP_FILE
    
    IMPORT_IMG_BTN --> ZIP_UPLOAD
    ZIP_UPLOAD --> ZIP_EXTRACT
    ZIP_EXTRACT --> FILE_WRITE
    FILE_WRITE --> IMG_DIR
```

Sources: [server/api/admin/entry/settings/exportImg.ts:20-52](), [server/api/admin/entry/settings/importImg.ts:35-81]()

Image operations use the `JSZip` library for compression and include metadata tracking through `image_info.json` containing file statistics and modification dates.

## Administrative API Reference

### Settings Management Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `api/admin/entry/settings/get` | GET | Retrieve current system settings | None |
| `api/admin/entry/settings/update` | POST | Update system configuration | Settings object |
| `api/admin/entry/settings/export` | GET | Export all system data | None |
| `api/admin/entry/settings/import` | POST | Import system data from backup | Multipart file |
| `api/admin/entry/settings/exportImg` | GET | Export image archive | None |
| `api/admin/entry/settings/importImg` | POST | Import image archive | ZIP file |

### Data Structure Definitions

The backup/restore system operates on these core database tables:

```mermaid
erDiagram
    SystemSetting {
        int id PK
        text title
        text description  
        text keywords
        text version
        boolean openRegister
        timestamp updateBy
    }
    
    User {
        int id PK
        text username
        text password
        text name
        text email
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
```

Sources: [server/api/admin/entry/settings/export.ts:5-14](), [server/api/admin/entry/settings/import.ts:62-64]()

The administrative system ensures data integrity through transaction-based operations and maintains referential consistency across related tables during backup and restore operations.

---

# Page: Admin Interface

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/css/calendar.css](assets/css/calendar.css)
- [layouts/admin.vue](layouts/admin.vue)
- [layouts/public.vue](layouts/public.vue)
- [nuxt.config.ts](nuxt.config.ts)
- [pages/admin/login.client.vue](pages/admin/login.client.vue)
- [pages/analysis/index.client.vue](pages/analysis/index.client.vue)
- [pages/calendar/index.client.vue](pages/calendar/index.client.vue)
- [pages/login.vue](pages/login.vue)
- [public/logo.png](public/logo.png)
- [server/api/entry/analytics/attribution.ts](server/api/entry/analytics/attribution.ts)
- [server/api/entry/analytics/daily.ts](server/api/entry/analytics/daily.ts)
- [server/api/entry/analytics/industryType.ts](server/api/entry/analytics/industryType.ts)
- [server/api/entry/analytics/month.ts](server/api/entry/analytics/month.ts)
- [server/api/entry/analytics/monthAnalysis.ts](server/api/entry/analytics/monthAnalysis.ts)
- [server/api/entry/analytics/payType.ts](server/api/entry/analytics/payType.ts)
- [server/api/entry/flow/all.ts](server/api/entry/flow/all.ts)
- [server/api/entry/flow/getAttributions.ts](server/api/entry/flow/getAttributions.ts)
- [server/api/entry/flow/getNames.ts](server/api/entry/flow/getNames.ts)
- [utils/common.ts](utils/common.ts)

</details>



The Admin Interface provides system administrators with dedicated tools for managing the Cashbook application, including user management, system configuration, and administrative oversight. This interface operates separately from the main user application with its own authentication system and specialized administrative functions.

For information about user authentication and session management, see [Authentication System](#6.2). For details about system backup and restoration procedures, see [Backup and Restore](#5.2).

## Architecture Overview

The admin interface follows a separate architectural pattern from the main application, with its own layout, authentication flow, and navigation system.

### Admin Interface Architecture

```mermaid
graph TB
    subgraph "Admin Access Points"
        PUBLIC_MENU["Public Layout Menu<br/>openAdmin()"]
        DIRECT_URL["Direct URL Access<br/>/admin"]
    end
    
    subgraph "Admin Authentication"
        ADMIN_LOGIN["AdminLogin<br/>pages/admin/login.client.vue"]
        ADMIN_AUTH["Admin Auth API<br/>api/admin/login"]
        ADMIN_COOKIE["Admin Cookie<br/>useCookie('Admin')"]
    end
    
    subgraph "Admin Layout System"
        ADMIN_LAYOUT["AdminLayout<br/>layouts/admin.vue"]
        ADMIN_NAV["Admin Navigation<br/>items[] menu"]
        ADMIN_LOGOUT["Admin Logout<br/>api/admin/logout"]
    end
    
    subgraph "Admin Modules"
        USERS["User Management<br/>/admin/users"]
        BOOKS["Book Management<br/>/admin/books"]
        TYPES["Type Relations<br/>/admin/typeRelations"]
        SETTINGS["System Settings<br/>/admin/settings"]
        WEBSITE["Go to Website<br/>window.open('/')"]
    end
    
    PUBLIC_MENU --> ADMIN_LOGIN
    DIRECT_URL --> ADMIN_LOGIN
    ADMIN_LOGIN --> ADMIN_AUTH
    ADMIN_AUTH --> ADMIN_COOKIE
    ADMIN_COOKIE --> ADMIN_LAYOUT
    ADMIN_LAYOUT --> ADMIN_NAV
    ADMIN_NAV --> USERS
    ADMIN_NAV --> BOOKS
    ADMIN_NAV --> TYPES
    ADMIN_NAV --> SETTINGS
    ADMIN_NAV --> WEBSITE
    ADMIN_LAYOUT --> ADMIN_LOGOUT
```

Sources: [layouts/admin.vue:1-193](), [pages/admin/login.client.vue:1-126](), [layouts/public.vue:170-172]()

## Authentication System

The admin interface uses a separate authentication system from regular users, with dedicated login credentials and session management.

### Admin Login Configuration

| Configuration | Location | Purpose |
|---------------|----------|---------|
| `adminUsername` | [nuxt.config.ts:42]() | Runtime config for admin username |
| `adminPassword` | [nuxt.config.ts:43]() | Runtime config for admin password |
| Admin Cookie | [pages/admin/login.client.vue:92-94]() | Session management |

### Admin Authentication Flow

```mermaid
sequenceDiagram
    participant User as "Admin User"
    participant Login as "AdminLogin Component"
    participant API as "Admin Auth API"
    participant Layout as "Admin Layout"
    
    User->>Login: Enter credentials
    Login->>Login: validate form
    Login->>API: POST /api/admin/login
    API-->>Login: Auth response
    Login->>Login: Set Admin cookie
    Login->>Layout: navigateTo('/admin/')
    Layout->>Layout: Check useCookie('Admin')
    Layout-->>User: Admin interface access
```

Sources: [pages/admin/login.client.vue:72-86](), [layouts/admin.vue:2-7]()

## Admin Layout and Navigation

The admin interface uses a dedicated layout with specialized navigation tailored for administrative tasks.

### Admin Navigation Structure

```mermaid
graph LR
    subgraph "Admin Menu Items"
        WEBSITE["去记账<br/>path: website"]
        USERS["用户<br/>path: users"]
        BOOKS["账本<br/>path: books"]
        TYPES["映射管理<br/>path: typeRelations"]
        SETTINGS["系统设置<br/>path: settings"]
        DOCS["文档站<br/>path: documentation"]
        GITHUB["Github<br/>path: github"]
    end
    
    subgraph "Navigation Actions"
        WEBSITE --> WINDOW_OPEN["window.open('/', '_blank')"]
        USERS --> NAV_USERS["navigateTo('/admin/users')"]
        BOOKS --> NAV_BOOKS["navigateTo('/admin/books')"]
        TYPES --> NAV_TYPES["navigateTo('/admin/typeRelations')"]
        SETTINGS --> NAV_SETTINGS["navigateTo('/admin/settings')"]
        DOCS --> TO_DOCS["toDocumentation()"]
        GITHUB --> TO_GITHUB["window.open(github_url)"]
    end
```

Sources: [layouts/admin.vue:28-57](), [layouts/admin.vue:59-73]()

### Layout Components

The admin layout includes several key components:

| Component | File Reference | Purpose |
|-----------|----------------|---------|
| App Bar | [layouts/admin.vue:82-116]() | Top navigation with title and logout |
| Navigation Drawer | [layouts/admin.vue:117-154]() | Side menu with admin modules |
| Main Content | [layouts/admin.vue:156-158]() | Page content area |
| Global Components | [layouts/admin.vue:159-161]() | Alert and confirm dialogs |

## Access Methods

### From Main Application

Users can access the admin interface from the main application through the system management menu:

```typescript
const openAdmin = () => {
  window.open(`/admin`, "_blank");
};
```

This function is accessible via the "后台管理" menu item in the public layout's system management dropdown.

Sources: [layouts/public.vue:170-172](), [layouts/public.vue:243-245]()

### Direct URL Access

Administrators can directly navigate to `/admin` to access the login page. The system automatically redirects authenticated admin users:

```typescript
if (useCookie("Admin").value) {
  navigateTo("/admin/");
}
```

Sources: [pages/admin/login.client.vue:92-94]()

## Administrative Modules

The admin interface provides access to several key administrative functions:

### Core Admin Functions

| Module | Route | Icon | Purpose |
|--------|-------|------|---------|
| User Management | `/admin/users` | `mdi-account` | Manage system users |
| Book Management | `/admin/books` | `mdi-order-numeric-ascending` | Manage user books |
| Type Relations | `/admin/typeRelations` | `mdi-shape-plus` | Manage CSV import mappings |
| System Settings | `/admin/settings` | `mdi-cog` | Configure system parameters |

### External Links

| Link | Action | Purpose |
|------|--------|---------|
| 去记账 | Opens main app | Quick access to user interface |
| 文档站 | `toDocumentation()` | Access documentation |
| Github | Opens repository | Access source code |

Sources: [layouts/admin.vue:30-46](), [layouts/admin.vue:60-69]()

## Security Features

### Authentication Requirements

The admin interface implements several security measures:

1. **Separate Authentication**: Admin login uses different credentials from regular users
2. **Session Management**: Admin sessions are managed independently via dedicated cookies
3. **Route Protection**: Admin routes require valid admin authentication
4. **Logout Functionality**: Secure logout clears admin sessions

### Admin Session Management

```mermaid
flowchart TD
    LOGIN["Admin Login"] --> VALIDATE["Validate Credentials"]
    VALIDATE -->|Valid| SET_COOKIE["Set Admin Cookie"]
    VALIDATE -->|Invalid| LOGIN_ERROR["Login Error"]
    SET_COOKIE --> ADMIN_ACCESS["Admin Interface Access"]
    ADMIN_ACCESS --> LOGOUT["Logout Action"]
    LOGOUT --> CLEAR_COOKIE["Clear Admin Cookie"]
    CLEAR_COOKIE --> REDIRECT["Redirect to Login"]
```

Sources: [layouts/admin.vue:2-7](), [pages/admin/login.client.vue:75-85]()

## Integration Points

### Runtime Configuration

The admin interface integrates with the application's runtime configuration:

```typescript
runtimeConfig: {
  adminUsername: "",
  adminPassword: "",
}
```

These settings control admin authentication and should be configured via environment variables in production deployments.

Sources: [nuxt.config.ts:42-43]()

### Theme and Styling

The admin interface uses a distinct dark theme with specific styling:

- Background color: `rgb(47, 47, 47)`
- Container styling with rounded corners disabled
- Dedicated admin-specific CSS classes
- Consistent with application's Vuetify theme system

Sources: [layouts/admin.vue:173-192]()

---

# Page: Backup and Restore

# Backup and Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pages/admin/settings/index.client.vue](pages/admin/settings/index.client.vue)
- [server/api/admin/entry/settings/export.ts](server/api/admin/entry/settings/export.ts)
- [server/api/admin/entry/settings/exportImg.ts](server/api/admin/entry/settings/exportImg.ts)
- [server/api/admin/entry/settings/import.ts](server/api/admin/entry/settings/import.ts)
- [server/api/admin/entry/settings/importImg.ts](server/api/admin/entry/settings/importImg.ts)

</details>



This document covers the comprehensive backup and restore functionality available to system administrators in the Cashbook application. The system provides two distinct backup mechanisms: complete system data backup (including all database tables) and receipt image backup. These features ensure data protection and enable full system recovery capabilities.

For information about general administrative features, see [Admin Interface](#5.1).

## System Data Backup and Restore

The Cashbook system provides complete database backup and restore functionality through JSON export/import operations. This mechanism captures all application data including user accounts, financial transactions, books, budgets, and system configurations.

### Database Tables Included

The backup system covers all critical database tables:

| Table Name | Purpose |
|------------|---------|
| `_prisma_migrations` | Database migration history |
| `SystemSetting` | Application configuration |
| `User` | User accounts and profiles |
| `Book` | Financial ledger containers |
| `Flow` | Transaction records |
| `Budget` | Budget planning data |
| `FixedFlow` | Recurring transaction templates |
| `TypeRelation` | Custom transaction categorizations |

### Backup Process

System administrators can initiate a complete data backup through the admin interface. The export process queries all tables using raw SQL and packages the results into a timestamped JSON file.

```mermaid
graph TD
    AdminUI["Admin Settings Page<br/>pages/admin/settings/index.client.vue"] --> ExportBtn["Export Button Click<br/>exportAll()"]
    ExportBtn --> ExportAPI["API Endpoint<br/>/api/admin/entry/settings/export"]
    ExportAPI --> QueryTables["Query All Tables<br/>prisma.$queryRawUnsafe()"]
    QueryTables --> TableList["Table Names Array<br/>_prisma_migrations<br/>SystemSetting<br/>User<br/>Book<br/>Flow<br/>Budget<br/>FixedFlow<br/>TypeRelation"]
    TableList --> BuildJSON["Build JSON Response<br/>allData object"]
    BuildJSON --> DownloadFile["Download JSON File<br/>Cashbook-backup-{timestamp}.json"]
    
    style AdminUI fill:#f9f9f9
    style ExportAPI fill:#e3f2fd
    style TableList fill:#e8f5e8
```

Sources: [server/api/admin/entry/settings/export.ts:1-36](), [pages/admin/settings/index.client.vue:29-43]()

### Restore Process

The restore functionality completely replaces existing system data with backed-up data. This process uses database transactions to ensure data integrity and includes automatic ID sequence management for PostgreSQL.

```mermaid
graph TD
    RestoreUI["Import Button Click<br/>importAll()"] --> FileSelect["File Selection Dialog<br/>input.type = 'file'"]
    FileSelect --> FileRead["FileReader API<br/>readAsText()"]
    FileRead --> FormData["FormData Creation<br/>multipart/form-data"]
    FormData --> ImportAPI["API Endpoint<br/>/api/admin/entry/settings/import"]
    ImportAPI --> ParseJSON["JSON Parsing<br/>JSON.parse()"]
    ParseJSON --> Transaction["Database Transaction<br/>prisma.$transaction()"]
    Transaction --> TruncateTables["TRUNCATE TABLE<br/>RESTART IDENTITY CASCADE"]
    TruncateTables --> BulkInsert["Bulk Insert<br/>INSERT INTO statements"]
    BulkInsert --> UpdateSequences["Update ID Sequences<br/>setval() for PostgreSQL"]
    UpdateSequences --> PreserveVersion["Preserve System Version<br/>SystemSetting.version"]
    PreserveVersion --> Success["Import Complete<br/>Success Response"]
    
    style RestoreUI fill:#f9f9f9
    style ImportAPI fill:#e3f2fd
    style Transaction fill:#fff3e0
    style Success fill:#e8f5e8
```

Sources: [server/api/admin/entry/settings/import.ts:1-158](), [pages/admin/settings/index.client.vue:45-74]()

## Image Backup and Restore

Receipt images are handled separately from system data through ZIP archive operations. This allows for efficient compression and transfer of potentially large image collections.

### Image Export Process

The image export functionality scans the configured images directory and creates a compressed ZIP archive containing all receipt images plus metadata.

```mermaid
graph TD
    ImageExportBtn["Image Export Button<br/>exportImgAll()"] --> ImageExportAPI["API Endpoint<br/>/api/admin/entry/settings/exportImg"]
    ImageExportAPI --> CheckImageDir["Check Images Directory<br/>path.join(dataPath, 'images')"]
    CheckImageDir --> ScanFiles["Scan Image Files<br/>fs.promises.readdir()"]
    ScanFiles --> CreateZip["Create JSZip Instance<br/>new JSZip()"]
    CreateZip --> AddFiles["Add Files to ZIP<br/>zip.file(filename, data)"]
    AddFiles --> CreateMetadata["Create Metadata<br/>image_info.json"]
    CreateMetadata --> GenerateZip["Generate ZIP Buffer<br/>zip.generateAsync()"]
    GenerateZip --> DownloadZip["Download ZIP File<br/>Cashbook-images-{timestamp}.zip"]
    
    style ImageExportBtn fill:#f9f9f9
    style ImageExportAPI fill:#e3f2fd
    style CreateZip fill:#fff3e0
    style DownloadZip fill:#e8f5e8
```

Sources: [server/api/admin/entry/settings/exportImg.ts:1-78](), [pages/admin/settings/index.client.vue:76-99]()

### Image Import Process

Image restoration extracts ZIP archives to the images directory, with duplicate detection and file conflict resolution.

The import process handles file conflicts by detecting existing files and providing statistics on imported, skipped, and failed operations.

Sources: [server/api/admin/entry/settings/importImg.ts:1-93](), [pages/admin/settings/index.client.vue:101-133]()

## Technical Implementation Details

### Database Transaction Management

The system data restore process implements comprehensive transaction handling to ensure atomicity. The entire restore operation occurs within a single database transaction, preventing partial imports that could corrupt the system state.

Key implementation features:
- **TRUNCATE CASCADE**: Removes all existing data while preserving table structure [server/api/admin/entry/settings/import.ts:49-51]()
- **ID Sequence Management**: Automatically updates PostgreSQL sequences after data import [server/api/admin/entry/settings/import.ts:99-119]()
- **Version Preservation**: Maintains current system version during restore [server/api/admin/entry/settings/import.ts:61-64]()

### File Storage Configuration

Image backup operations depend on the runtime configuration for determining the storage path:

```typescript
const runtimeConfig = useRuntimeConfig();
let dataPath = String(runtimeConfig.dataPath);
if (!dataPath) {
  dataPath = process.cwd();
}
const invoicePath = path.join(dataPath, "images");
```

Sources: [server/api/admin/entry/settings/exportImg.ts:8-13](), [server/api/admin/entry/settings/importImg.ts:25-30]()

### Error Handling and Statistics

Both backup mechanisms provide detailed operation statistics and comprehensive error handling:

- **Import Statistics**: Track total, imported, skipped, and error counts
- **Transaction Rollback**: Automatic rollback on any operation failure
- **File Validation**: Format verification for uploaded files
- **Progress Tracking**: Real-time operation status in the UI

### API Endpoint Summary

| Endpoint | Method | Purpose | Response Type |
|----------|--------|---------|---------------|
| `/api/admin/entry/settings/export` | GET | Export system data | JSON |
| `/api/admin/entry/settings/import` | POST | Import system data | JSON status |
| `/api/admin/entry/settings/exportImg` | GET | Export images | ZIP binary |
| `/api/admin/entry/settings/importImg` | POST | Import images | JSON status |

### Security Considerations

The backup and restore functionality is protected by admin-level authentication middleware. All operations require administrator privileges and are performed within the admin layout context.

- **Authentication Required**: Admin middleware protection [pages/admin/settings/index.client.vue:5]()
- **File Type Validation**: Strict validation of uploaded file formats
- **Transaction Safety**: Database-level transaction protection for data integrity

Sources: [pages/admin/settings/index.client.vue:1-6](), [server/api/admin/entry/settings/import.ts:38-125](), [server/api/admin/entry/settings/importImg.ts:19-22]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/GlobalConfirm.vue](components/GlobalConfirm.vue)
- [components/dialog/FlowAutoDeduplicationDialog.vue](components/dialog/FlowAutoDeduplicationDialog.vue)
- [components/dialog/FlowAutoMergeDialog.vue](components/dialog/FlowAutoMergeDialog.vue)
- [middleware/auth.ts](middleware/auth.ts)
- [pages/500.vue](pages/500.vue)
- [prisma/migrations/20250206090137_update_user_email/migration.sql](prisma/migrations/20250206090137_update_user_email/migration.sql)
- [prisma/migrations/20250209061645_add_flow_and_book/migration.sql](prisma/migrations/20250209061645_add_flow_and_book/migration.sql)
- [prisma/migrations/20250316033948_fix_budget_month/migration.sql](prisma/migrations/20250316033948_fix_budget_month/migration.sql)
- [prisma/schema.prisma](prisma/schema.prisma)
- [server/api/check.ts](server/api/check.ts)
- [server/api/checkuser.ts](server/api/checkuser.ts)
- [server/api/entry/flow/condidate/autos.ts](server/api/entry/flow/condidate/autos.ts)
- [server/api/entry/flow/condidate/confirm.ts](server/api/entry/flow/condidate/confirm.ts)
- [server/api/entry/flow/condidate/ignore.ts](server/api/entry/flow/condidate/ignore.ts)
- [server/api/entry/flow/condidate/ignoreAll.ts](server/api/entry/flow/condidate/ignoreAll.ts)
- [server/api/entry/flow/deduplication/autos.ts](server/api/entry/flow/deduplication/autos.ts)
- [utils/confirm.ts](utils/confirm.ts)
- [utils/flag.ts](utils/flag.ts)

</details>



This document covers the advanced functionality of the Cashbook application, including automated transaction reconciliation (auto-merge), duplicate detection and removal (deduplication), and the authentication system that secures the application. These features enhance the user experience by automating common data management tasks and ensuring secure access to financial data.

For basic transaction management features, see [Flow Management](#4.1). For administrative backup and restore capabilities, see [Backup and Restore](#5.2).

## Auto-merge Transaction Reconciliation

The auto-merge system automatically identifies and reconciles matching income and expenditure transactions, helping users balance their accounts by eliminating offsetting entries. This feature is particularly useful for handling transfers between accounts or refunds.

### Auto-merge Architecture

```mermaid
graph TB
    subgraph "Auto-merge Flow Detection"
        AutoMergeDialog["FlowAutoMergeDialog.vue"]
        CandidateAPI["api/entry/flow/condidate/autos"]
        ConfirmAPI["api/entry/flow/condidate/confirm"]
        IgnoreAPI["api/entry/flow/condidate/ignore"]
        IgnoreAllAPI["api/entry/flow/condidate/ignoreAll"]
    end
    
    subgraph "Database Layer"
        FlowTable["Flow Table"]
        EliminateField["eliminate: 0|1|-1"]
    end
    
    subgraph "UI Components"
        MergeButton["Auto-merge Button"]
        CandidateTable["Candidate Pairs Table"]
        ConfirmDialog["Confirmation Dialog"]
    end
    
    MergeButton --> AutoMergeDialog
    AutoMergeDialog --> CandidateAPI
    CandidateAPI --> FlowTable
    FlowTable --> CandidateTable
    CandidateTable --> ConfirmAPI
    CandidateTable --> IgnoreAPI
    CandidateTable --> IgnoreAllAPI
    ConfirmAPI --> EliminateField
    IgnoreAPI --> EliminateField
    IgnoreAllAPI --> EliminateField
```

Sources: `components/dialog/FlowAutoMergeDialog.vue`, `server/api/entry/flow/condidate/autos.ts`, `server/api/entry/flow/condidate/confirm.ts`, `server/api/entry/flow/condidate/ignore.ts`, `server/api/entry/flow/condidate/ignoreAll.ts`

### Candidate Detection Algorithm

The system identifies merge candidates by finding expenditure transactions that have matching income or non-accounting entries with identical amounts. The detection logic is implemented in [server/api/entry/flow/condidate/autos.ts:11-42]().

**Detection Criteria:**
- Expenditure flows with `eliminate: 0` (unprocessed)
- Matching income or "不计收支" (non-accounting) flows
- Identical `money` amounts
- Same `bookId` context

**Elimination States:**
| Value | Status | Description |
|-------|--------|-------------|
| `0` | Unprocessed | Available for auto-merge |
| `1` | Merged | Successfully reconciled |
| `-1` | Ignored | Excluded from future processing |

### Auto-merge User Interface

The `FlowAutoMergeDialog` component provides a full-screen interface for reviewing and processing merge candidates:

```mermaid
graph LR
    subgraph "Dialog Components"
        CandidateList["Candidate Pairs List"]
        ActionButtons["Action Buttons"]
        IgnoreAllBtn["Ignore All Button"]
    end
    
    subgraph "Data Structure"
        CandidatePair["CandidatePair Interface"]
        OutFlow["out: Flow"]
        InFlow["in: Flow"]
    end
    
    subgraph "User Actions"
        ConfirmBalance["confirmBalance()"]
        IgnoreBalance["ignoreBalance()"]
        IgnoreAllBalance["ignoreAllBalance()"]
    end
    
    CandidateList --> CandidatePair
    CandidatePair --> OutFlow
    CandidatePair --> InFlow
    ActionButtons --> ConfirmBalance
    ActionButtons --> IgnoreBalance
    IgnoreAllBtn --> IgnoreAllBalance
```

Sources: `components/dialog/FlowAutoMergeDialog.vue:1-136`

The interface displays candidates in a structured table format with expenditure and income columns, showing payment methods, categories, dates, descriptions, names, and amounts for easy comparison.

## Deduplication System

The deduplication system identifies and manages potentially duplicate financial transactions based on configurable matching criteria, allowing users to clean up their data efficiently.

### Deduplication Detection Logic

```mermaid
graph TB
    subgraph "Detection Configuration"
        CriteriaConfig["deduplicationCriteria"]
        NameMatch["name matching"]
        DescMatch["description matching"]
        TypeMatch["industryType matching"]
        FlowTypeMatch["flowType matching"]
        PayTypeMatch["payType matching"]
    end
    
    subgraph "Core Detection"
        BaseConditions["Base Conditions"]
        SameDay["same day"]
        SameMoney["same money"]
        DynamicCriteria["Dynamic Criteria"]
    end
    
    subgraph "Processing Pipeline"
        FlowQuery["All Flows Query"]
        SimilarityCheck["Similarity Detection"]
        GroupCreation["Duplicate Groups"]
        ProcessedTracking["Processed IDs Set"]
    end
    
    CriteriaConfig --> NameMatch
    CriteriaConfig --> DescMatch
    CriteriaConfig --> TypeMatch
    CriteriaConfig --> FlowTypeMatch
    CriteriaConfig --> PayTypeMatch
    
    BaseConditions --> SameDay
    BaseConditions --> SameMoney
    BaseConditions --> DynamicCriteria
    
    DynamicCriteria --> NameMatch
    DynamicCriteria --> DescMatch
    DynamicCriteria --> TypeMatch
    DynamicCriteria --> FlowTypeMatch
    DynamicCriteria --> PayTypeMatch
    
    FlowQuery --> SimilarityCheck
    SimilarityCheck --> BaseConditions
    SimilarityCheck --> GroupCreation
    GroupCreation --> ProcessedTracking
```

Sources: `server/api/entry/flow/deduplication/autos.ts:1-97`, `components/dialog/FlowAutoDeduplicationDialog.vue:18-25`

### Deduplication Criteria Configuration

The system provides flexible criteria selection implemented in [components/dialog/FlowAutoDeduplicationDialog.vue:19-25]():

```typescript
const deduplicationCriteria = ref({
  name: true,
  description: true,
  industryType: true,
  flowType: true,
  payType: true,
});
```

**Base Criteria (Always Applied):**
- Same date (`day` field)
- Identical amount (`money` field)

**Optional Criteria (User Configurable):**
- Transaction name matching
- Description matching  
- Industry type matching
- Flow type matching
- Payment type matching

### Duplicate Group Processing

The detection algorithm in [server/api/entry/flow/deduplication/autos.ts:38-90]() groups similar transactions:

1. **Sequential Processing**: Iterates through all flows to avoid missing combinations
2. **Processed Tracking**: Uses `Set<number>` to track already grouped transactions
3. **Group Formation**: Creates arrays of similar flows for user review
4. **Metadata Return**: Provides total group count and duplicate count statistics

## Authentication System

The authentication system provides secure access control using JWT tokens, route protection middleware, and session management.

### Authentication Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        LoginPage["Login Page"]
        AuthCookie["Authorization Cookie"]
        LocalStorage["Local Storage"]
    end
    
    subgraph "Middleware Layer"
        AuthMiddleware["auth.ts middleware"]
        RouteProtection["Route Protection"]
        UserValidation["User Validation"]
    end
    
    subgraph "API Layer"
        CheckUserAPI["api/checkuser"]
        CheckAPI["api/check"]
        UserInfoAPI["User Info Endpoint"]
    end
    
    subgraph "Database Layer"
        UserTable["User Table"]
        UserCount["User Count Check"]
        UserLookup["User Lookup"]
    end
    
    subgraph "Error Handling"
        ErrorPage500["500 Error Page"]
        LoginRedirect["Login Redirect"]
        CacheClearing["Cache Clearing"]
    end
    
    LoginPage --> AuthCookie
    AuthCookie --> AuthMiddleware
    AuthMiddleware --> CheckUserAPI
    CheckUserAPI --> UserTable
    UserTable --> UserLookup
    
    AuthMiddleware --> RouteProtection
    RouteProtection --> UserValidation
    UserValidation --> ErrorPage500
    UserValidation --> LoginRedirect
    
    CheckAPI --> UserCount
    ErrorPage500 --> CacheClearing
    CacheClearing --> LocalStorage
```

Sources: `middleware/auth.ts`, `server/api/checkuser.ts`, `server/api/check.ts`, `pages/500.vue`

### Route Protection Middleware

The `auth.ts` middleware implements comprehensive route protection:

**Authentication Flow:**
1. **Cookie Extraction**: Retrieves `Authorization` cookie value [middleware/auth.ts:10]()
2. **User Validation**: Calls `/api/checkuser` endpoint with Authorization header [middleware/auth.ts:5-13]()
3. **Error Handling**: Redirects to 500 page on API errors [middleware/auth.ts:15-16]()
4. **Session Cleanup**: Clears storage on invalid sessions [middleware/auth.ts:19-21]()
5. **Login Redirect**: Redirects to login with callback URL [middleware/auth.ts:23, 33-36]()

**Global State Management:**
The middleware updates `GlobalUserInfo.value` on successful authentication [middleware/auth.ts:28](), providing user context throughout the application.

### Session Management

```mermaid
graph LR
    subgraph "Session Storage"
        AuthCookie["Authorization Cookie"]
        BookName["bookName localStorage"]
        BookId["bookId localStorage"]
        UserInfo["GlobalUserInfo state"]
    end
    
    subgraph "Session Operations"
        SessionCreate["Session Creation"]
        SessionValidate["Session Validation"]
        SessionClear["Session Clearing"]
    end
    
    subgraph "Clear Operations"
        LocalStorageClear["localStorage.clear()"]
        SessionStorageClear["sessionStorage.clear()"]
        CookieClear["Cookie Clearing Loop"]
    end
    
    SessionCreate --> AuthCookie
    SessionCreate --> BookName
    SessionCreate --> BookId
    SessionCreate --> UserInfo
    
    SessionValidate --> AuthCookie
    SessionValidate --> UserInfo
    
    SessionClear --> LocalStorageClear
    SessionClear --> SessionStorageClear
    SessionClear --> CookieClear
```

Sources: `middleware/auth.ts:19-21`, `pages/500.vue:44-58`

### User Validation APIs

**CheckUser Endpoint** [server/api/checkuser.ts:1-16]():
- Extracts `userId` from JWT token
- Performs database lookup in `User` table
- Returns boolean success/failure status
- Automatically deletes invalid cookies

**System Check Endpoint** [server/api/check.ts:1-9]():
- Counts total users in system
- Returns `false` if no users exist (initial setup state)
- Used for determining if system initialization is required

## Global Confirmation System

The application implements a centralized confirmation dialog system for user action verification across all advanced features.

### Confirmation Architecture

```mermaid
graph TB
    subgraph "Confirmation State"
        ConfirmModel["ConfirmModel Interface"]
        GlobalModels["GlobalConfirmModels ref"]
        ThisModel["ThisConfirmModel ref"]
        DialogFlag["openConfirmDialogFlag ref"]
    end
    
    subgraph "Confirmation Actions"
        ConfirmAction["confirm()"]
        CancelAction["cancel()"]
        CloseAction["close()"]
        CloseConfirm["closeConfirm()"]
    end
    
    subgraph "UI Component"
        GlobalConfirmVue["GlobalConfirm.vue"]
        VDialog["v-dialog"]
        ActionButtons["Action Buttons"]
    end
    
    subgraph "Usage Examples"
        AutoMergeConfirm["Auto-merge Confirmation"]
        DeduplicationConfirm["Deduplication Confirmation"]
        DeleteConfirm["Delete Confirmation"]
    end
    
    ConfirmModel --> ThisModel
    ThisModel --> GlobalConfirmVue
    GlobalConfirmVue --> VDialog
    VDialog --> ActionButtons
    
    ActionButtons --> ConfirmAction
    ActionButtons --> CancelAction
    ActionButtons --> CloseAction
    
    ConfirmAction --> CloseConfirm
    CancelAction --> CloseConfirm
    CloseAction --> CloseConfirm
    
    AutoMergeConfirm --> ConfirmModel
    DeduplicationConfirm --> ConfirmModel
    DeleteConfirm --> ConfirmModel
```

Sources: `utils/confirm.ts`, `components/GlobalConfirm.vue`

### Confirmation Interface

The `ConfirmModel` interface [utils/confirm.ts:1-10]() defines the confirmation structure:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `title` | string | Yes | Dialog title |
| `content` | string | Yes | Dialog content/message |
| `confirmText` | string | No | Custom confirm button text |
| `cancelText` | string | No | Custom cancel button text |
| `closeText` | string | No | Custom close button text |
| `confirm` | Function | Yes | Confirmation callback |
| `cancel` | Function | No | Cancellation callback |
| `close` | Function | No | Close callback |

### Dialog Queue Management

The `Confirm.open()` method [utils/confirm.ts:17-31]() handles dialog chaining:
- Detects existing open dialogs
- Implements 100ms delay for dialog-to-dialog transitions
- Prevents dialog stacking conflicts
- Maintains smooth user experience

Sources: `utils/confirm.ts:17-31`, `components/GlobalConfirm.vue:4-30`

---

# Page: Auto-merge and Deduplication

# Auto-merge and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/dialog/FlowAutoDeduplicationDialog.vue](components/dialog/FlowAutoDeduplicationDialog.vue)
- [components/dialog/FlowAutoMergeDialog.vue](components/dialog/FlowAutoMergeDialog.vue)
- [prisma/migrations/20250206090137_update_user_email/migration.sql](prisma/migrations/20250206090137_update_user_email/migration.sql)
- [prisma/migrations/20250209061645_add_flow_and_book/migration.sql](prisma/migrations/20250209061645_add_flow_and_book/migration.sql)
- [prisma/migrations/20250316033948_fix_budget_month/migration.sql](prisma/migrations/20250316033948_fix_budget_month/migration.sql)
- [prisma/schema.prisma](prisma/schema.prisma)
- [server/api/entry/flow/condidate/autos.ts](server/api/entry/flow/condidate/autos.ts)
- [server/api/entry/flow/condidate/confirm.ts](server/api/entry/flow/condidate/confirm.ts)
- [server/api/entry/flow/condidate/ignore.ts](server/api/entry/flow/condidate/ignore.ts)
- [server/api/entry/flow/condidate/ignoreAll.ts](server/api/entry/flow/condidate/ignoreAll.ts)
- [server/api/entry/flow/deduplication/autos.ts](server/api/entry/flow/deduplication/autos.ts)
- [utils/flag.ts](utils/flag.ts)

</details>



This document covers the automated financial transaction processing features in Cashbook, specifically the auto-merge (balance reconciliation) and auto-deduplication systems. These features help users automatically identify and process matching transactions to maintain accurate financial records.

The auto-merge system identifies pairs of expense and income transactions that can be balanced against each other, while the deduplication system detects and removes duplicate transaction entries. For information about manual flow management, see [Flow Management](#4.1).

## Auto-merge System Overview

The auto-merge system automatically identifies potential transaction pairs for balance reconciliation (平账). It matches expense flows (`flowType: "支出"`) with income or neutral flows (`flowType: "收入"` or `flowType: "不计收支"`) that have identical amounts, allowing users to balance their books by converting matched pairs to neutral transactions.

### Auto-merge Process Flow

```mermaid
flowchart TD
    start["User opens Auto-merge Dialog"] --> fetch["fetchCandidates()"]
    fetch --> api["POST /api/entry/flow/condidate/autos"]
    api --> query["Query unmerged expenses\n(eliminate: 0, flowType: '支出')"]
    query --> match["Find matching income/neutral flows\nwith same money amount"]
    match --> pairs["Return CandidatePair[] objects"]
    pairs --> display["Display in FlowAutoMergeDialog"]
    display --> user_choice{User Action}
    
    user_choice -->|"平账"| confirm["confirmBalance()"]
    user_choice -->|"忽略"| ignore["ignoreBalance()"]
    user_choice -->|"忽略全部"| ignore_all["ignoreAllBalance()"]
    
    confirm --> confirm_api["POST /api/entry/flow/condidate/confirm"]
    ignore --> ignore_api["POST /api/entry/flow/condidate/ignore"]
    ignore_all --> ignore_all_api["POST /api/entry/flow/condidate/ignoreAll"]
    
    confirm_api --> update_flows["Update Flow records:\neliminate: 1\nflowType: '不计收支'"]
    ignore_api --> mark_ignored["Update Flow record:\neliminate: -1"]
    ignore_all_api --> mark_all_ignored["Update multiple Flow records:\neliminate: -1"]
    
    update_flows --> refresh["Refresh candidate list"]
    mark_ignored --> refresh
    mark_all_ignored --> close["Close dialog"]
    refresh --> display
```

Sources: [components/dialog/FlowAutoMergeDialog.vue:42-56](), [server/api/entry/flow/condidate/autos.ts:4-42](), [server/api/entry/flow/condidate/confirm.ts:3-30]()

### Candidate Detection Algorithm

The system uses a matching algorithm to identify potential merge candidates:

```mermaid
flowchart TB
    flows_table[("Flow Table")] --> filter_expenses["Filter expenses:\nflowType = '支出'\neliminate = 0"]
    filter_expenses --> expense_loop["For each expense"]
    
    expense_loop --> search_candidates["Search for candidates:\nflowType IN ('收入', '不计收支')\nmoney = expense.money\nbookId = expense.bookId"]
    
    search_candidates --> found_match{Match found?}
    found_match -->|Yes| create_pair["Create CandidatePair:\n{out: expense, in: candidate}"]
    found_match -->|No| next_expense["Next expense"]
    
    create_pair --> add_to_results["Add to candidatePairs[]"]
    add_to_results --> next_expense
    next_expense --> more_expenses{More expenses?}
    more_expenses -->|Yes| expense_loop
    more_expenses -->|No| return_results["Return candidatePairs"]
```

Sources: [server/api/entry/flow/condidate/autos.ts:11-41]()

## Auto-deduplication System Overview

The auto-deduplication system identifies potential duplicate transactions based on configurable criteria including date, amount, and various transaction attributes. Users can customize detection rules and manually review suspected duplicates before removal.

### Deduplication Detection Process

```mermaid
flowchart TD
    start["User opens Deduplication Dialog"] --> load_criteria["Initialize deduplicationCriteria:\nname, description, industryType,\nflowType, payType"]
    load_criteria --> fetch["fetchDuplicates()"]
    fetch --> api["POST /api/entry/flow/deduplication/autos"]
    
    api --> get_flows["Get all flows for bookId\nordered by day DESC"]
    get_flows --> init_loop["Initialize:\nduplicateGroups = []\nprocessedIds = Set()"]
    
    init_loop --> flow_loop["For each flow in allFlows"]
    flow_loop --> check_processed{Flow already processed?}
    check_processed -->|Yes| next_flow["Continue to next flow"]
    check_processed -->|No| find_similar["Find similar flows matching:\n- Same day\n- Same money\n- User-selected criteria"]
    
    find_similar --> criteria_check["Check selected criteria:\nname, description, industryType,\nflowType, payType"]
    criteria_check --> has_matches{Similar flows found?}
    
    has_matches -->|Yes| create_group["Create duplicate group:\n[current, ...similarRecords]"]
    has_matches -->|No| next_flow
    
    create_group --> mark_processed["Add group members to processedIds"]
    mark_processed --> add_group["Add group to duplicateGroups"]
    add_group --> next_flow
    
    next_flow --> more_flows{More flows to process?}
    more_flows -->|Yes| flow_loop
    more_flows -->|No| return_data["Return DuplicateData:\n{duplicateGroups, totalGroups, totalDuplicates}"]
```

Sources: [server/api/entry/flow/deduplication/autos.ts:4-97](), [components/dialog/FlowAutoDeduplicationDialog.vue:28-41]()

### Configurable Detection Criteria

The deduplication system allows users to customize which fields to compare:

| Criterion | Description | Database Field |
|-----------|-------------|----------------|
| Date & Amount | Always checked (mandatory) | `day`, `money` |
| Name | Transaction name/title | `name` |
| Description | Additional details/notes | `description` |
| Flow Type | Income/Expense/Neutral | `flowType` |
| Industry Type | Category classification | `industryType` |
| Payment Type | Payment method | `payType` |

Sources: [components/dialog/FlowAutoDeduplicationDialog.vue:19-25](), [server/api/entry/flow/deduplication/autos.ts:11-17]()

## Database Schema Integration

The auto-merge and deduplication systems rely on the `Flow` table's `eliminate` field to track processing status:

```mermaid
erDiagram
    Flow ||--|| eliminate_status : "tracks via eliminate field"
    
    Flow {
        int id PK
        int userId FK
        string bookId FK
        string day
        string flowType "收入/支出/不计收支"
        string industryType
        string payType
        float money
        string name
        string description
        int eliminate "0=unprocessed, 1=merged, -1=ignored"
    }
    
    eliminate_status {
        int value
        string meaning
        string description
    }
```

The `eliminate` field values:
- `0`: Unprocessed (eligible for auto-merge)
- `1`: Merged/balanced (converted to neutral flow)
- `-1`: Ignored (excluded from future auto-merge)

Sources: [prisma/schema.prisma:45-60](), [prisma/migrations/20250209061645_add_flow_and_book/migration.sql:5-7]()

## API Endpoints

### Auto-merge Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/entry/flow/condidate/autos` | POST | Find merge candidates | `bookId` |
| `/api/entry/flow/condidate/confirm` | POST | Execute merge | `outId`, `inIds[]`, `bookId` |
| `/api/entry/flow/condidate/ignore` | POST | Ignore single candidate | `id`, `bookId` |
| `/api/entry/flow/condidate/ignoreAll` | POST | Ignore multiple candidates | `ids[]`, `bookId` |

### Auto-deduplication Endpoints

| Endpoint | Method | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `/api/entry/flow/deduplication/autos` | POST | Find duplicates | `bookId`, `criteria` object |

Sources: [server/api/entry/flow/condidate/autos.ts:4-42](), [server/api/entry/flow/condidate/confirm.ts:3-30](), [server/api/entry/flow/deduplication/autos.ts:4-97]()

## User Interface Components

### FlowAutoMergeDialog Component

The auto-merge dialog (`FlowAutoMergeDialog.vue`) provides a tabular interface showing expense and income pairs with action buttons for each candidate pair.

Key features:
- Displays `CandidatePair[]` objects in a hierarchical table structure
- Provides "平账" (merge) and "忽略" (ignore) actions per pair
- Includes "忽略全部" (ignore all) bulk action
- Automatically refreshes candidate list after operations

Sources: [components/dialog/FlowAutoMergeDialog.vue:1-226](), [utils/flag.ts:18]()

### FlowAutoDeduplicationDialog Component

The deduplication dialog (`FlowAutoDeduplicationDialog.vue`) presents suspected duplicate groups with configurable detection criteria.

Key features:
- Interactive criteria selection checkboxes
- Groups duplicates by similarity 
- Displays detailed transaction information in expandable cards
- Allows individual deletion of suspected duplicates
- Real-time criteria adjustment and re-detection

Sources: [components/dialog/FlowAutoDeduplicationDialog.vue:1-302](), [utils/flag.ts:19]()

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/css/calendar.css](assets/css/calendar.css)
- [components/GlobalConfirm.vue](components/GlobalConfirm.vue)
- [layouts/admin.vue](layouts/admin.vue)
- [layouts/public.vue](layouts/public.vue)
- [middleware/auth.ts](middleware/auth.ts)
- [nuxt.config.ts](nuxt.config.ts)
- [pages/500.vue](pages/500.vue)
- [pages/calendar/index.client.vue](pages/calendar/index.client.vue)
- [pages/login.vue](pages/login.vue)
- [public/logo.png](public/logo.png)
- [server/api/check.ts](server/api/check.ts)
- [server/api/checkuser.ts](server/api/checkuser.ts)
- [utils/common.ts](utils/common.ts)
- [utils/confirm.ts](utils/confirm.ts)

</details>



This document covers the authentication and authorization mechanisms in the Cashbook application, including user login/logout, session management, route protection middleware, and access control for both regular users and administrators. For information about user administration and management features, see [Admin Interface](#5.1).

## Authentication Architecture

The Cashbook application implements a JWT-based authentication system with cookie storage, supporting both regular users and administrators through separate authentication flows.

```mermaid
graph TB
    subgraph "Client Layer"
        LOGIN_PAGE["pages/login.vue<br/>Login Interface"]
        PUBLIC_LAYOUT["layouts/public.vue<br/>User Interface"]
        ADMIN_LAYOUT["layouts/admin.vue<br/>Admin Interface"]
    end
    
    subgraph "Middleware Layer"
        AUTH_MIDDLEWARE["middleware/auth.ts<br/>Route Protection"]
        UNAUTH_MIDDLEWARE["unauthenticatedOnly<br/>Login Page Protection"]
    end
    
    subgraph "API Layer"
        LOGIN_API["server/api/login.ts<br/>User Authentication"]
        LOGOUT_API["server/api/logout.ts<br/>Session Termination"]
        CHECKUSER_API["server/api/checkuser.ts<br/>Session Validation"]
        CHECK_API["server/api/check.ts<br/>User Existence Check"]
        ADMIN_LOGIN["server/api/admin/login.ts<br/>Admin Authentication"]
        ADMIN_LOGOUT["server/api/admin/logout.ts<br/>Admin Logout"]
    end
    
    subgraph "Storage Layer"
        COOKIES["Authorization Cookie<br/>JWT Token Storage"]
        LOCAL_STORAGE["localStorage<br/>User Preferences"]
    end
    
    subgraph "Utilities"
        CHECK_SIGNIN["utils/common.ts<br/>checkSignIn()"]
        GLOBAL_USER["GlobalUserInfo<br/>User State"]
    end
    
    LOGIN_PAGE --> LOGIN_API
    LOGIN_PAGE --> CHECK_API
    AUTH_MIDDLEWARE --> CHECKUSER_API
    PUBLIC_LAYOUT --> LOGOUT_API
    ADMIN_LAYOUT --> ADMIN_LOGOUT
    
    LOGIN_API --> COOKIES
    CHECKUSER_API --> COOKIES
    CHECK_SIGNIN --> COOKIES
    
    AUTH_MIDDLEWARE --> GLOBAL_USER
    
    style AUTH_MIDDLEWARE fill:#f9f,stroke:#333,stroke-width:2px
    style COOKIES fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [middleware/auth.ts:1-40](), [pages/login.vue:1-317](), [layouts/public.vue:17-26](), [server/api/checkuser.ts:1-16](), [utils/common.ts:6-9]()

## Authentication Flow

The authentication process follows a clear sequence for both user login and route protection:

```mermaid
sequenceDiagram
    participant U as "User"
    participant P as "Protected Page"
    participant AM as "auth middleware"
    participant CU as "/api/checkuser"
    participant L as "/login page"
    participant LA as "/api/login"
    participant C as "Authorization Cookie"
    
    U->>P: "Navigate to protected route"
    P->>AM: "Execute middleware"
    AM->>CU: "Validate session"
    CU->>C: "Check Authorization cookie"
    
    alt "Valid Session"
        CU-->>AM: "User data"
        AM->>P: "Allow access"
        P-->>U: "Show page content"
    else "Invalid Session"
        CU-->>AM: "Authentication failed"
        AM->>L: "Redirect to login"
        L-->>U: "Show login form"
        U->>LA: "Submit credentials"
        LA->>C: "Set Authorization cookie"
        LA-->>L: "Login success"
        L->>P: "Redirect to original page"
    end
```

Sources: [middleware/auth.ts:2-40](), [pages/login.vue:46-55](), [server/api/checkuser.ts:3-15]()

## Route Protection Middleware

The `auth` middleware provides automatic route protection for authenticated pages:

### Middleware Implementation

The authentication middleware [`middleware/auth.ts:1-40`]() performs the following operations:

1. **Session Validation**: Calls `/api/checkuser` with the Authorization cookie
2. **User State Management**: Sets `GlobalUserInfo.value` on successful validation  
3. **Error Handling**: Redirects to `/500` on API errors
4. **Redirect Logic**: Sends unauthenticated users to `/login` with callback URL
5. **Cleanup**: Removes invalid tokens and local storage on authentication failure

### Usage Pattern

Protected pages declare authentication requirements using:

```typescript
definePageMeta({
  layout: "public",
  middleware: ["auth"],
});
```

This pattern is used in [`pages/calendar/index.client.vue:231-234`]() and other protected routes.

Sources: [middleware/auth.ts:1-40](), [pages/calendar/index.client.vue:231-234]()

## Login System

### Login Page Components

The login system [`pages/login.vue:1-317`]() provides:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| **Login Form** | User authentication | Username/password validation, form validation rules |
| **Registration Dialog** | User registration | Optional based on `SystemConfig.openRegister` |
| **Theme Toggle** | UI preferences | Light/dark mode persistence |
| **Navigation Links** | External resources | GitHub and documentation links |

### Authentication Logic

The login process includes:

1. **Form Validation**: Username (≥4 chars) and password (≥8 chars) validation
2. **API Integration**: POST to `/api/login` with credentials
3. **Session Establishment**: Automatic cookie setting on successful login
4. **Redirect Handling**: Returns to original page via `callbackUrl` parameter
5. **Registration Flow**: Optional user self-registration when enabled

### Unauthenticated Route Protection

Pages like login use `unauthenticatedOnly: true` in [`pages/login.vue:2-4`]() to prevent authenticated users from accessing login forms.

Sources: [pages/login.vue:1-317]()

## Session Management

### Cookie-Based Sessions

The application uses HTTP-only cookies for session storage:

- **Cookie Name**: `Authorization` 
- **Content**: JWT tokens
- **Validation**: Via `checkSignIn()` function in [`utils/common.ts:6-9`]()
- **Cleanup**: Automatic removal on logout or session invalidation

### Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Unauthenticated
    Unauthenticated --> Authenticated: "Login Success"
    Authenticated --> Unauthenticated: "Logout"
    Authenticated --> Unauthenticated: "Session Expired"
    Authenticated --> Validated: "Middleware Check"
    Validated --> Authenticated: "Valid Token"
    Validated --> Unauthenticated: "Invalid Token"
```

### Global User State

The `GlobalUserInfo` reactive reference maintains current user information across the application, populated by the auth middleware upon successful validation.

Sources: [utils/common.ts:6-9](), [middleware/auth.ts:28-29]()

## User Types and Access Control

### Regular Users

- **Authentication**: Through `/api/login` endpoint
- **Layout**: `public` layout with user-specific navigation
- **Permissions**: Access to financial data within their accounts
- **Logout**: Via [`layouts/public.vue:17-26`]() menu system

### Administrator Users

- **Authentication**: Separate admin login system
- **Layout**: `admin` layout for administrative functions  
- **Permissions**: System-wide access to user management and settings
- **Logout**: Via [`layouts/admin.vue:2-7`]() interface

### Registration Control

User registration availability is controlled by `SystemConfig.openRegister` flag, checked in [`pages/login.vue:37-39`]().

Sources: [layouts/public.vue:17-26](), [layouts/admin.vue:2-7](), [pages/login.vue:37-39]()

## API Endpoints

### Core Authentication Endpoints

| Endpoint | Method | Purpose | Implementation |
|----------|--------|---------|----------------|
| `/api/login` | POST | User authentication | Server-side credential validation |
| `/api/logout` | GET | Session termination | Cookie cleanup and redirect |
| `/api/checkuser` | GET | Session validation | Token verification via `getUserId()` |
| `/api/check` | GET | System status | Checks if any users exist |

### Admin Authentication Endpoints

| Endpoint | Method | Purpose | Implementation |
|----------|--------|---------|----------------|
| `/api/admin/login` | POST | Admin authentication | Administrative credential validation |
| `/api/admin/logout` | GET | Admin session termination | Admin-specific logout handling |

### Session Validation Logic

The `/api/checkuser` endpoint [`server/api/checkuser.ts:3-15`]() performs:

1. **User ID Extraction**: Via `getUserId(event)` helper
2. **Database Lookup**: Validates user exists in database
3. **Cookie Management**: Removes invalid cookies automatically
4. **Response Format**: Returns boolean success indicator

Sources: [server/api/checkuser.ts:1-16](), [server/api/check.ts:1-9]()

## Configuration

### Runtime Configuration

Authentication settings in [`nuxt.config.ts:37-44`]() include:

- `authSecret`: JWT signing secret
- `adminUsername`: Default admin username  
- `adminPassword`: Default admin password

### Security Considerations

The system implements several security measures:

1. **Token Validation**: Automatic session validation on protected routes
2. **Cleanup Procedures**: Removal of invalid tokens and local storage
3. **Error Handling**: Graceful handling of authentication failures
4. **Redirect Protection**: Callback URL validation to prevent open redirects

Sources: [nuxt.config.ts:37-44](), [middleware/auth.ts:18-24]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.github/workflows/release-docker.yaml](.github/workflows/release-docker.yaml)
- [.github/workflows/release-mysql-docker.yaml](.github/workflows/release-mysql-docker.yaml)
- [.github/workflows/release-pgsql-docker.yaml](.github/workflows/release-pgsql-docker.yaml)
- [.github/workflows/release-sqlite-docker.yaml](.github/workflows/release-sqlite-docker.yaml)
- [.github/workflows/release-sqlserver-docker.yaml](.github/workflows/release-sqlserver-docker.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/manifest.json](public/manifest.json)

</details>



This document provides technical information for developers contributing to or extending the Cashbook application. It covers the development environment setup, build processes, containerization, and CI/CD pipeline architecture.

For information about setting up a local development environment, see [Development Setup](#7.1). For details about the automated build and deployment processes, see [CI/CD Pipeline](#7.2). For contribution guidelines and community standards, see [Contributing Guidelines](#7.3).

## Technology Stack Overview

The Cashbook application is built using a modern full-stack JavaScript architecture with the following core technologies:

| Component | Technology | Version |
|-----------|------------|---------|
| Frontend Framework | Nuxt.js | 3.15.4 |
| UI Framework | Vue.js | latest |
| Component Library | Vuetify | - |
| ORM | Prisma | 6.9.0 |
| Authentication | JWT | 9.0.2 |
| Charts | ECharts | 5.6.0 |
| Build Tool | Node.js | 20 |
| Containerization | Docker | Multi-platform |

**Development Architecture Overview**

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_SERVER[nuxt dev --host 0.0.0.0]
        HOT_RELOAD["Hot Module Replacement"]
        ENV_CONFIG[".env Configuration"]
    end
    
    subgraph "Build System"
        NUXT_BUILD["nuxt build"]
        PRISMA_GENERATE["npx prisma generate"]
        OUTPUT_DIR[".output Directory"]
    end
    
    subgraph "Database Layer"
        PRISMA_SCHEMA["prisma/schema.prisma"]
        DB_MIGRATIONS["Database Migrations"]
        MULTI_DB["PostgreSQL | MySQL | SQLite | SQL Server"]
    end
    
    subgraph "Container System"
        DOCKERFILE_BUILD["Docker Multi-stage Build"]
        NODE_ALPINE["node:20-alpine3.21"]
        ENTRYPOINT_SH["docker/entrypoint.sh"]
    end
    
    DEV_SERVER --> HOT_RELOAD
    ENV_CONFIG --> DEV_SERVER
    
    NUXT_BUILD --> OUTPUT_DIR
    PRISMA_GENERATE --> NUXT_BUILD
    PRISMA_SCHEMA --> PRISMA_GENERATE
    
    DB_MIGRATIONS --> MULTI_DB
    PRISMA_SCHEMA --> DB_MIGRATIONS
    
    OUTPUT_DIR --> DOCKERFILE_BUILD
    DOCKERFILE_BUILD --> NODE_ALPINE
    ENTRYPOINT_SH --> NODE_ALPINE
    
    style DEV_SERVER fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style NUXT_BUILD fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style MULTI_DB fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style DOCKERFILE_BUILD fill:#ffebee,stroke:#c62828,stroke-width:2px
```

Sources: [package.json:1-32](), [Dockerfile:1-57](), [.env:1-11]()

## Development Scripts and Commands

The application provides several npm scripts for development workflow:

**Core Development Commands**

```mermaid
graph LR
    subgraph "Development Commands"
        NPM_DEV["npm run dev"]
        NPM_BUILD["npm run build"]
        NPM_GENERATE["npm run generate"]
        NPM_PREVIEW["npm run preview"]
        NPM_POSTINSTALL["npm run postinstall"]
    end
    
    subgraph "Underlying Processes"
        NUXT_DEV["nuxt dev --host 0.0.0.0"]
        NUXT_BUILD_CMD["nuxt build"]
        NUXT_GENERATE_CMD["nuxt generate"]
        NUXT_PREVIEW_CMD["nuxt preview"]
        NUXT_PREPARE["nuxt prepare"]
    end
    
    subgraph "Database Operations"
        PRISMA_GEN["prisma generate"]
        PRISMA_MIGRATE["prisma migrate"]
        PRISMA_STUDIO["prisma studio"]
    end
    
    NPM_DEV --> NUXT_DEV
    NPM_BUILD --> NUXT_BUILD_CMD
    NPM_GENERATE --> NUXT_GENERATE_CMD
    NPM_PREVIEW --> NUXT_PREVIEW_CMD
    NPM_POSTINSTALL --> NUXT_PREPARE
    
    NUXT_BUILD_CMD --> PRISMA_GEN
    NUXT_DEV --> PRISMA_GEN
```

| Command | Purpose | Port/Output |
|---------|---------|-------------|
| `npm run dev` | Start development server with hot reload | localhost:3000 (--host 0.0.0.0) |
| `npm run build` | Build production application | `.output/` directory |
| `npm run generate` | Generate static site | Static files |
| `npm run preview` | Preview production build | Preview server |
| `npm run postinstall` | Prepare Nuxt environment | Nuxt preparation |

Sources: [package.json:7-12]()

## Multi-Database Architecture

The Cashbook application supports multiple database providers through a branch-based architecture:

**Database Branch Structure**

```mermaid
graph TB
    subgraph "Repository Branches"
        MAIN_BRANCH["main (PostgreSQL)"]
        MYSQL_BRANCH["main-mysql"]
        SQLITE_BRANCH["main-sqlite"]
        SQLSERVER_BRANCH["main-sqlserver"]
        PGSQL_BRANCH["main-pgsql"]
    end
    
    subgraph "Docker Images"
        LATEST_IMAGE["dingdangdog/cashbook:latest"]
        MYSQL_IMAGE["dingdangdog/cashbook:latest-mysql"]
        SQLITE_IMAGE["dingdangdog/cashbook:latest-sqlite"]
        SQLSERVER_IMAGE["dingdangdog/cashbook:latest-sqlserver"]
        PGSQL_IMAGE["dingdangdog/cashbook:latest-pgsql"]
    end
    
    subgraph "Database Connections"
        POSTGRESQL_DB["PostgreSQL Database"]
        MYSQL_DB["MySQL Database"]
        SQLITE_DB["SQLite Database"]
        SQLSERVER_DB["SQL Server Database"]
    end
    
    MAIN_BRANCH --> LATEST_IMAGE
    MYSQL_BRANCH --> MYSQL_IMAGE
    SQLITE_BRANCH --> SQLITE_IMAGE
    SQLSERVER_BRANCH --> SQLSERVER_IMAGE
    PGSQL_BRANCH --> PGSQL_IMAGE
    
    LATEST_IMAGE --> POSTGRESQL_DB
    MYSQL_IMAGE --> MYSQL_DB
    SQLITE_IMAGE --> SQLITE_DB
    SQLSERVER_IMAGE --> SQLSERVER_DB
    PGSQL_IMAGE --> POSTGRESQL_DB
    
    style MAIN_BRANCH fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style LATEST_IMAGE fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style POSTGRESQL_DB fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

Sources: [README.md:45-51]()

## Docker Build System

The application uses a multi-stage Docker build process optimized for production deployment:

**Docker Build Architecture**

```mermaid
graph TB
    subgraph "Builder Stage"
        BUILDER_BASE["FROM node:20-alpine3.21"]
        COPY_PACKAGE["COPY package*.json"]
        NPM_INSTALL_BUILD["npm install"]
        COPY_SOURCE["COPY . ."]
        PRISMA_GENERATE_BUILD["npx prisma generate"]
        NPM_BUILD_STAGE["npm run build"]
    end
    
    subgraph "Runner Stage"
        RUNNER_BASE["FROM node:20-alpine3.21"]
        COPY_OUTPUT["COPY --from=builder /app/.output/"]
        COPY_MODULES["COPY --from=builder /app/.output/server/node_modules/"]
        COPY_PRISMA["COPY --from=builder /app/.output/server/node_modules/.prisma/"]
        COPY_SCHEMA["COPY ./prisma/"]
        COPY_ENTRYPOINT["COPY ./docker/entrypoint.sh"]
        INSTALL_PRISMA_CLI["npm install -g prisma@6.2.1"]
    end
    
    subgraph "Environment Variables"
        DATABASE_URL_ENV["DATABASE_URL"]
        NUXT_APP_VERSION_ENV["NUXT_APP_VERSION=4.2.0"]
        NUXT_DATA_PATH_ENV["NUXT_DATA_PATH=/app/data"]
        NUXT_AUTH_SECRET_ENV["NUXT_AUTH_SECRET"]
        NUXT_ADMIN_USERNAME_ENV["NUXT_ADMIN_USERNAME"]
        NUXT_ADMIN_PASSWORD_ENV["NUXT_ADMIN_PASSWORD"]
        PORT_ENV["PORT=9090"]
    end
    
    subgraph "Runtime Configuration"
        VOLUME_DATA["VOLUME /app/data/"]
        EXPOSE_PORT["EXPOSE 9090"]
        ENTRYPOINT_EXEC["ENTRYPOINT /app/entrypoint.sh"]
    end
    
    BUILDER_BASE --> COPY_PACKAGE
    COPY_PACKAGE --> NPM_INSTALL_BUILD
    NPM_INSTALL_BUILD --> COPY_SOURCE
    COPY_SOURCE --> PRISMA_GENERATE_BUILD
    PRISMA_GENERATE_BUILD --> NPM_BUILD_STAGE
    
    RUNNER_BASE --> COPY_OUTPUT
    COPY_OUTPUT --> COPY_MODULES
    COPY_MODULES --> COPY_PRISMA
    COPY_PRISMA --> COPY_SCHEMA
    COPY_SCHEMA --> COPY_ENTRYPOINT
    COPY_ENTRYPOINT --> INSTALL_PRISMA_CLI
    
    NPM_BUILD_STAGE --> COPY_OUTPUT
    
    INSTALL_PRISMA_CLI --> DATABASE_URL_ENV
    DATABASE_URL_ENV --> VOLUME_DATA
    VOLUME_DATA --> EXPOSE_PORT
    EXPOSE_PORT --> ENTRYPOINT_EXEC
    
    style BUILDER_BASE fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style RUNNER_BASE fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style DATABASE_URL_ENV fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Environment Variables Configuration**

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `DATABASE_URL` | `postgresql://postgres:123456@localhost:5432/cashbook?schema=public` | Database connection string |
| `NUXT_APP_VERSION` | `4.2.0` | Application version identifier |
| `NUXT_DATA_PATH` | `/app/data` | Data storage path for uploads |
| `NUXT_AUTH_SECRET` | `auth123` | JWT token encryption secret |
| `NUXT_ADMIN_USERNAME` | `admin` | Admin interface username |
| `NUXT_ADMIN_PASSWORD` | (encrypted hash) | Admin interface password hash |
| `PORT` | `9090` | Application server port |

Sources: [Dockerfile:1-57](), [docker/docker-compose.yaml:12-18]()

## CI/CD Pipeline Architecture

The project implements automated build and deployment through GitHub Actions with support for multiple database variants:

**GitHub Actions Workflow Structure**

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG_PUSH["push: tags: v*.*.*"]
    end
    
    subgraph "Parallel Workflows"
        MAIN_WORKFLOW["release-docker.yaml"]
        MYSQL_WORKFLOW["release-mysql-docker.yaml"]
        PGSQL_WORKFLOW["release-pgsql-docker.yaml"]
        SQLITE_WORKFLOW["release-sqlite-docker.yaml"]
        SQLSERVER_WORKFLOW["release-sqlserver-docker.yaml"]
    end
    
    subgraph "Build Process"
        CHECKOUT_CODE["Checkout code"]
        GET_VERSION["Get version from tag"]
        DOCKER_LOGIN["Log in to Docker Hub"]
        SETUP_BUILDX["Set up Docker Buildx"]
        BUILD_PUSH["Build and push multi-platform"]
        CLEANUP["Clean up Docker images"]
    end
    
    subgraph "Docker Images Output"
        MAIN_IMAGES["latest, {VERSION}"]
        MYSQL_IMAGES["latest-mysql, {VERSION}-mysql"]
        PGSQL_IMAGES["latest-pgsql, {VERSION}-pgsql"]
        SQLITE_IMAGES["latest-sqlite, {VERSION}-sqlite"]
        SQLSERVER_IMAGES["latest-sqlserver, {VERSION}-sqlserver"]
    end
    
    TAG_PUSH --> MAIN_WORKFLOW
    TAG_PUSH --> MYSQL_WORKFLOW
    TAG_PUSH --> PGSQL_WORKFLOW
    TAG_PUSH --> SQLITE_WORKFLOW
    TAG_PUSH --> SQLSERVER_WORKFLOW
    
    MAIN_WORKFLOW --> CHECKOUT_CODE
    CHECKOUT_CODE --> GET_VERSION
    GET_VERSION --> DOCKER_LOGIN
    DOCKER_LOGIN --> SETUP_BUILDX
    SETUP_BUILDX --> BUILD_PUSH
    BUILD_PUSH --> CLEANUP
    
    BUILD_PUSH --> MAIN_IMAGES
    MYSQL_WORKFLOW --> MYSQL_IMAGES
    PGSQL_WORKFLOW --> PGSQL_IMAGES
    SQLITE_WORKFLOW --> SQLITE_IMAGES
    SQLSERVER_WORKFLOW --> SQLSERVER_IMAGES
    
    style TAG_PUSH fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style BUILD_PUSH fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style MAIN_IMAGES fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Multi-Platform Build Configuration**

The CI/CD system builds for multiple architectures simultaneously:

| Platform | Architecture | Workflow Command |
|----------|--------------|------------------|
| Linux AMD64 | x86_64 | `--platform linux/amd64,linux/arm64` |
| Linux ARM64 | aarch64 | `--platform linux/amd64,linux/arm64` |

**Version Management**

```bash
# Version extraction from Git tags
VERSION=$(git describe --tags --always --match 'v*' | sed -n 's|^v\([0-9]*\.[0-9]*\.[0-9]*\)\(-.*\)\{0,1\}|\1|p')
```

Sources: [.github/workflows/release-docker.yaml:1-44](), [.github/workflows/release-mysql-docker.yaml:1-47](), [.github/workflows/release-pgsql-docker.yaml:1-47](), [.github/workflows/release-sqlite-docker.yaml:1-47](), [.github/workflows/release-sqlserver-docker.yaml:1-47]()

## Development Environment Configuration

The development environment uses environment variables for configuration management:

**Local Development Configuration**

```mermaid
graph LR
    subgraph "Environment Files"
        ENV_FILE[".env"]
        ENV_EXAMPLE[".env.example"]
    end
    
    subgraph "Configuration Categories"
        NODE_ENV_CONFIG["NODE_ENV=development"]
        DATABASE_CONFIG["Database Configuration"]
        APP_CONFIG["Application Configuration"]
        AUTH_CONFIG["Authentication Configuration"]
        ADMIN_CONFIG["Admin Configuration"]
    end
    
    subgraph "Database Settings"
        DB_PROVIDER["DATEBASE_PROVIDER=postgresql"]
        DB_URL["DATABASE_URL"]
    end
    
    subgraph "Application Settings"
        APP_VERSION["NUXT_APP_VERSION=4.1.7"]
        DATA_PATH["NUXT_DATA_PATH"]
    end
    
    subgraph "Security Settings"
        AUTH_SECRET["NUXT_AUTH_SECRET=auth123"]
        ADMIN_USERNAME["NUXT_ADMIN_USERNAME=admin"]
        ADMIN_PASSWORD["NUXT_ADMIN_PASSWORD (hashed)"]
    end
    
    ENV_FILE --> NODE_ENV_CONFIG
    NODE_ENV_CONFIG --> DATABASE_CONFIG
    DATABASE_CONFIG --> DB_PROVIDER
    DATABASE_CONFIG --> DB_URL
    
    NODE_ENV_CONFIG --> APP_CONFIG
    APP_CONFIG --> APP_VERSION
    APP_CONFIG --> DATA_PATH
    
    NODE_ENV_CONFIG --> AUTH_CONFIG
    AUTH_CONFIG --> AUTH_SECRET
    
    NODE_ENV_CONFIG --> ADMIN_CONFIG
    ADMIN_CONFIG --> ADMIN_USERNAME
    ADMIN_CONFIG --> ADMIN_PASSWORD
    
    style ENV_FILE fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style DATABASE_CONFIG fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style AUTH_CONFIG fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Environment Variable Mapping**

| Local Development | Production Container | Purpose |
|-------------------|---------------------|---------|
| `NODE_ENV=development` | `production` | Runtime environment |
| `DATABASE_URL` (local) | `DATABASE_URL` (container) | Database connection |
| `NUXT_DATA_PATH` (local path) | `/app/data` | File storage location |
| Development auth secrets | Production auth secrets | Security configuration |

Sources: [.env:1-11]()

## Progressive Web App (PWA) Configuration

The application includes PWA capabilities through manifest configuration:

**PWA Manifest Structure**

```json
{
  "name": "Cashbook",
  "short_name": "Cashbook", 
  "description": "Cashbook, 快速记账!",
  "start_url": ".",
  "display": "standalone",
  "background_color": "#ffffff"
}
```

The PWA configuration includes multiple icon sizes for different device contexts, supporting both standard and maskable icon formats at 192x192 and 512x512 resolutions.

Sources: [public/manifest.json:1-35]()

## Development Workflow Integration

The development system integrates multiple tools and processes for efficient development:

**Integration Points**

```mermaid
graph TB
    subgraph "Code Management"
        GIT_REPO["Git Repository"]
        BRANCH_STRATEGY["Multi-branch Strategy"]
        TAG_VERSIONING["Semantic Versioning Tags"]
    end
    
    subgraph "Local Development"
        LOCAL_ENV["Local Environment"]
        HOT_RELOAD_DEV["Hot Reload Development"]
        PRISMA_STUDIO_ACCESS["Prisma Studio Access"]
    end
    
    subgraph "Database Development"
        SCHEMA_CHANGES["Schema Changes"]
        MIGRATION_GENERATION["Migration Generation"]
        DATABASE_SEEDING["Database Seeding"]
    end
    
    subgraph "Build Verification"
        LOCAL_BUILD["Local Build Testing"]
        DOCKER_BUILD_TEST["Docker Build Testing"]
        MULTI_PLATFORM_VERIFY["Multi-platform Verification"]
    end
    
    subgraph "Deployment Pipeline"
        CI_TRIGGERS["CI/CD Triggers"]
        AUTOMATED_TESTING["Automated Testing"]
        IMAGE_PUBLISHING["Image Publishing"]
    end
    
    GIT_REPO --> BRANCH_STRATEGY
    BRANCH_STRATEGY --> TAG_VERSIONING
    
    LOCAL_ENV --> HOT_RELOAD_DEV
    LOCAL_ENV --> PRISMA_STUDIO_ACCESS
    
    SCHEMA_CHANGES --> MIGRATION_GENERATION
    MIGRATION_GENERATION --> DATABASE_SEEDING
    
    LOCAL_BUILD --> DOCKER_BUILD_TEST
    DOCKER_BUILD_TEST --> MULTI_PLATFORM_VERIFY
    
    TAG_VERSIONING --> CI_TRIGGERS
    CI_TRIGGERS --> AUTOMATED_TESTING
    AUTOMATED_TESTING --> IMAGE_PUBLISHING
    
    style GIT_REPO fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style LOCAL_ENV fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style CI_TRIGGERS fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

This integrated workflow supports continuous development while maintaining production stability across multiple database variants and deployment architectures.

Sources: [package.json:1-32](), [Dockerfile:1-57](), [.github/workflows/release-docker.yaml:1-44]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env](.env)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/manifest.json](public/manifest.json)

</details>



This document covers setting up a local development environment for the Cashbook application, including prerequisites, environment configuration, build processes, and Docker-based development workflows. For information about production deployment, see [Getting Started](#2). For CI/CD pipeline details, see [CI/CD Pipeline](#7.2).

## Prerequisites and Technology Stack

The Cashbook application is built using modern web technologies with a full-stack JavaScript approach. The development environment requires specific tools and versions to ensure compatibility.

### Required Tools

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | 20+ | Runtime environment |  
| npm | Latest | Package management |
| Docker | Latest | Containerization |
| PostgreSQL | 17+ | Primary database |

The application uses Nuxt.js 3 as the meta-framework, combining Vue.js for the frontend with server-side rendering capabilities. The technology stack includes Prisma ORM for type-safe database operations, Vuetify for UI components, and ECharts for data visualization.

**Sources:** [package.json:1-32](), [Dockerfile:1-16]()

## Development Environment Architecture

```mermaid
graph TB
    subgraph "Development Machine"
        IDE["IDE/Editor<br/>Code Editing"]
        NODE["Node.js 20<br/>Runtime Environment"]
        NPM["npm<br/>Package Manager"]
    end
    
    subgraph "Development Server"
        NUXT_DEV["nuxt dev<br/>Development Server<br/>Port 9090"]
        HMR["Hot Module Reload<br/>Live Updates"]
        SSR["Server-Side Rendering<br/>API Routes"]
    end
    
    subgraph "Database Layer"
        PRISMA_CLI["prisma generate<br/>Type Generation"]
        PRISMA_CLIENT["@prisma/client<br/>Database Access"]
        PG_DEV["PostgreSQL<br/>Development DB"]
    end
    
    subgraph "File System"
        SRC_FILES["Source Files<br/>pages/, components/, server/"]
        ENV_FILE[".env<br/>Environment Config"]
        PRISMA_SCHEMA["prisma/schema.prisma<br/>Database Schema"]
    end
    
    IDE --> SRC_FILES
    NODE --> NUXT_DEV
    NPM --> NODE
    NUXT_DEV --> HMR
    NUXT_DEV --> SSR
    PRISMA_CLI --> PRISMA_CLIENT
    PRISMA_CLIENT --> PG_DEV
    ENV_FILE --> NUXT_DEV
    PRISMA_SCHEMA --> PRISMA_CLI
    SRC_FILES --> NUXT_DEV
```

**Sources:** [package.json:7-12](), [.env:1-11]()

## Local Development Setup

### Environment Configuration

Create a `.env` file in the project root with the following development-specific variables:

```bash
NODE_ENV="development"
DATEBASE_PROVIDER="postgresql"  
DATABASE_URL="postgresql://postgres:123456@127.0.0.1:5432/cashbook?schema=sample"
NUXT_APP_VERSION="4.2.0"
NUXT_DATA_PATH="./data"
NUXT_AUTH_SECRET="auth123"
NUXT_ADMIN_USERNAME="admin"
NUXT_ADMIN_PASSWORD="fb35e9343a1c095ce1c1d1eb6973dc570953159441c3ee315ecfefb6ed05f4cc"
```

The `DATABASE_URL` follows Prisma's connection string format and must match your local PostgreSQL instance. The `NUXT_DATA_PATH` specifies where uploaded files (receipts) are stored during development.

### Installation and Startup

1. **Install Dependencies:**
   ```bash
   npm install
   ```
   This installs all packages listed in `package.json` and triggers the `postinstall` script which runs `nuxt prepare`.

2. **Generate Prisma Client:**
   ```bash
   npx prisma generate
   ```
   Creates type-safe database client based on the schema.

3. **Start Development Server:**
   ```bash
   npm run dev
   ```
   Launches the Nuxt development server with hot module replacement on `0.0.0.0:9090`.

**Sources:** [package.json:7-12](), [.env:1-11]()

## Build Process and Code Generation

```mermaid
graph LR
    subgraph "Source Code"
        SCHEMA["prisma/schema.prisma<br/>Database Schema"]
        VUE_PAGES["pages/*.vue<br/>Route Components"]
        SERVER_API["server/api/*.ts<br/>API Endpoints"]
        COMPONENTS["components/*.vue<br/>UI Components"]
    end
    
    subgraph "Build Tools"
        PRISMA_GEN["npx prisma generate<br/>Type Generation"]
        NUXT_BUILD["nuxt build<br/>Production Build"]
        NUXT_DEV["nuxt dev<br/>Development Mode"]
    end
    
    subgraph "Generated Code"
        PRISMA_CLIENT["node_modules/.prisma/client<br/>Type-Safe DB Client"]
        NUXT_OUTPUT[".output/<br/>Production Bundle"]
        NUXT_TEMP[".nuxt/<br/>Development Cache"]
    end
    
    subgraph "Runtime"
        DEV_SERVER["Development Server<br/>localhost:9090"]
        PROD_SERVER["Production Server<br/>Node.js Runtime"]
    end
    
    SCHEMA --> PRISMA_GEN
    PRISMA_GEN --> PRISMA_CLIENT
    
    VUE_PAGES --> NUXT_BUILD
    SERVER_API --> NUXT_BUILD
    COMPONENTS --> NUXT_BUILD
    NUXT_BUILD --> NUXT_OUTPUT
    
    VUE_PAGES --> NUXT_DEV
    SERVER_API --> NUXT_DEV  
    COMPONENTS --> NUXT_DEV
    NUXT_DEV --> NUXT_TEMP
    
    NUXT_OUTPUT --> PROD_SERVER
    NUXT_TEMP --> DEV_SERVER
    PRISMA_CLIENT --> DEV_SERVER
    PRISMA_CLIENT --> PROD_SERVER
```

The build process involves two main code generation steps:

1. **Prisma Client Generation:** Creates type-safe database client from the schema
2. **Nuxt Build Process:** Compiles Vue components, API routes, and assets

**Sources:** [package.json:8-11](), [Dockerfile:12-13]()

## Docker Development Workflow

### Development with Docker Compose

The application provides a complete Docker Compose setup for local development that includes both the application and PostgreSQL database.

```mermaid
graph TB
    subgraph "Docker Compose Environment"
        subgraph "cashbook4 Container"
            APP["Cashbook Application<br/>dingdangdog/cashbook:4.1.0<br/>Port 9090"]
            APP_DATA["Volume Mount<br/>./data:/app/data"]
        end
        
        subgraph "cashbook_db Container"  
            PG_DB["PostgreSQL 17.4<br/>postgres:17.4-alpine3.21<br/>Port 5432"]
            DB_DATA["Volume Mount<br/>./db:/var/lib/postgresql/data"]
        end
    end
    
    subgraph "Host File System"
        LOCAL_DATA["./data/<br/>Application Data"]
        LOCAL_DB["./db/<br/>Database Files"] 
        COMPOSE_FILE["docker-compose.yaml<br/>Service Configuration"]
    end
    
    APP --> PG_DB
    APP_DATA --> LOCAL_DATA
    DB_DATA --> LOCAL_DB
    COMPOSE_FILE --> APP
    COMPOSE_FILE --> PG_DB
```

### Docker Environment Configuration

The Docker Compose setup uses environment variables for configuration:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@cashbook_db:5432/cashbook?schema=public` |
| `NUXT_DATA_PATH` | File storage location | `/app/data` |
| `NUXT_AUTH_SECRET` | JWT secret key | `auth_secret` |
| `NUXT_ADMIN_USERNAME` | Admin username | `admin` |
| `NUXT_ADMIN_PASSWORD` | Encrypted admin password | Pre-generated hash |

### Starting the Development Environment

```bash
# Start both application and database
docker-compose -f docker/docker-compose.yaml up -d

# View logs
docker-compose -f docker/docker-compose.yaml logs -f

# Stop services
docker-compose -f docker/docker-compose.yaml down
```

**Sources:** [docker/docker-compose.yaml:1-36]()

## Container Build Process

### Multi-Stage Dockerfile

The application uses a multi-stage Docker build to optimize image size and build efficiency:

```mermaid
graph TB
    subgraph "Builder Stage"
        NODE_BUILDER["node:20-alpine3.21<br/>Builder Image"]
        COPY_PKG["COPY package*.json<br/>Package Files"]
        NPM_INSTALL["npm install<br/>Dependencies"]
        COPY_SRC["COPY .<br/>Source Code"]
        PRISMA_GEN_BUILD["npx prisma generate<br/>Generate Client"]
        NPM_BUILD["npm run build<br/>Production Build"]
    end
    
    subgraph "Runner Stage"
        NODE_RUNNER["node:20-alpine3.21<br/>Runtime Image"]
        COPY_OUTPUT["COPY --from=builder<br/>.output/ & node_modules/"]
        COPY_PRISMA["COPY --from=builder<br/>node_modules/.prisma/"]
        COPY_SCHEMA["COPY ./prisma/<br/>Schema Files"]
        COPY_ENTRYPOINT["COPY ./docker/entrypoint.sh<br/>Startup Script"]
        INSTALL_PRISMA["npm install -g prisma@6.2.1<br/>Prisma CLI"]
    end
    
    subgraph "Runtime Environment"
        ENV_VARS["Environment Variables<br/>DATABASE_URL, NUXT_*"]
        VOLUME_DATA["VOLUME /app/data/<br/>File Storage"]
        EXPOSE_PORT["EXPOSE 9090<br/>Application Port"]
        ENTRYPOINT_EXEC["ENTRYPOINT entrypoint.sh<br/>Container Startup"]
    end
    
    NODE_BUILDER --> COPY_PKG
    COPY_PKG --> NPM_INSTALL  
    NPM_INSTALL --> COPY_SRC
    COPY_SRC --> PRISMA_GEN_BUILD
    PRISMA_GEN_BUILD --> NPM_BUILD
    
    NPM_BUILD --> NODE_RUNNER
    NODE_RUNNER --> COPY_OUTPUT
    COPY_OUTPUT --> COPY_PRISMA
    COPY_PRISMA --> COPY_SCHEMA
    COPY_SCHEMA --> COPY_ENTRYPOINT
    COPY_ENTRYPOINT --> INSTALL_PRISMA
    
    INSTALL_PRISMA --> ENV_VARS
    ENV_VARS --> VOLUME_DATA
    VOLUME_DATA --> EXPOSE_PORT
    EXPOSE_PORT --> ENTRYPOINT_EXEC
```

### Build Optimization Features

The Dockerfile includes several optimization strategies:

- **Pre-installed Prisma CLI:** Global installation improves container startup speed
- **Multi-stage build:** Separates build dependencies from runtime dependencies  
- **Selective copying:** Only production-necessary files are included in final image
- **Alpine Linux base:** Minimal footprint for security and size

**Sources:** [Dockerfile:1-57]()

## Database Development Setup

### Schema Management

The application uses Prisma for database schema management and migrations. The schema is defined in `prisma/schema.prisma` and supports multiple database providers through environment configuration.

### Development Database Commands

```bash
# Generate Prisma client
npx prisma generate

# Apply schema changes
npx prisma db push

# Reset database  
npx prisma db reset

# View database in browser
npx prisma studio
```

The `DATEBASE_PROVIDER` environment variable controls which database adapter is used, supporting `postgresql`, `mysql`, `sqlite`, and `sqlserver`.

**Sources:** [.env:2-3](), [Dockerfile:36]()

## File Structure and Development Paths

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `pages/` | Vue.js route components | Auto-generated routing |
| `components/` | Reusable Vue components | UI building blocks |
| `server/api/` | Nuxt API routes | Backend endpoints |
| `server/utils/` | Server utilities | Shared backend logic |
| `prisma/` | Database schema | `schema.prisma` |
| `public/` | Static assets | Images, manifest |
| `data/` | Runtime data storage | Uploaded files |

The `NUXT_DATA_PATH` environment variable configures where runtime files (like receipt images) are stored during development.

**Sources:** [.env:6](), [Dockerfile:41](), [.dockerignore:1-8]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-docker.yaml](.github/workflows/release-docker.yaml)
- [.github/workflows/release-mysql-docker.yaml](.github/workflows/release-mysql-docker.yaml)
- [.github/workflows/release-pgsql-docker.yaml](.github/workflows/release-pgsql-docker.yaml)
- [.github/workflows/release-sqlite-docker.yaml](.github/workflows/release-sqlite-docker.yaml)
- [.github/workflows/release-sqlserver-docker.yaml](.github/workflows/release-sqlserver-docker.yaml)

</details>



This document covers the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Cashbook application. The pipeline is implemented using GitHub Actions and handles automated Docker image builds for multiple database variants across multiple platforms.

For information about local development setup and build processes, see [Development Setup](#7.1). For deployment and configuration details, see [Getting Started](#2).

## Overview

The Cashbook CI/CD pipeline is designed to automatically build and distribute Docker images whenever new versions are tagged in the repository. The system supports multiple database backends through separate branches and creates corresponding Docker images for each variant.

## Pipeline Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        TAG["Tag Push<br/>Pattern: v*.*.*"]
    end
    
    subgraph "GitHub Actions Workflows"
        MAIN_WORKFLOW["release-docker.yaml<br/>Main Branch"]
        MYSQL_WORKFLOW["release-mysql-docker.yaml<br/>main-mysql Branch"]
        PGSQL_WORKFLOW["release-pgsql-docker.yaml<br/>main-pgsql Branch"]
        SQLITE_WORKFLOW["release-sqlite-docker.yaml<br/>main-sqlite Branch"]
        SQLSERVER_WORKFLOW["release-sqlserver-docker.yaml<br/>main-sqlserver Branch"]
    end
    
    subgraph "Build Process"
        CHECKOUT["actions/checkout@v4<br/>Repository Checkout"]
        VERSION["Get Version<br/>Extract from Git Tag"]
        LOGIN["docker/login-action@v3<br/>Docker Hub Authentication"]
        BUILDX["docker/setup-buildx-action@v3<br/>Multi-platform Setup"]
        BUILD["docker buildx build<br/>Multi-platform Build"]
    end
    
    subgraph "Docker Registry"
        HUB["Docker Hub<br/>dingdangdog/cashbook"]
        IMAGES["Docker Images<br/>Multiple Tags & Variants"]
    end
    
    TAG --> MAIN_WORKFLOW
    TAG --> MYSQL_WORKFLOW
    TAG --> PGSQL_WORKFLOW
    TAG --> SQLITE_WORKFLOW
    TAG --> SQLSERVER_WORKFLOW
    
    MAIN_WORKFLOW --> CHECKOUT
    MYSQL_WORKFLOW --> CHECKOUT
    PGSQL_WORKFLOW --> CHECKOUT
    SQLITE_WORKFLOW --> CHECKOUT
    SQLSERVER_WORKFLOW --> CHECKOUT
    
    CHECKOUT --> VERSION
    VERSION --> LOGIN
    LOGIN --> BUILDX
    BUILDX --> BUILD
    BUILD --> HUB
    HUB --> IMAGES
```

**Sources:** [.github/workflows/release-docker.yaml:1-44](), [.github/workflows/release-mysql-docker.yaml:1-47](), [.github/workflows/release-pgsql-docker.yaml:1-47](), [.github/workflows/release-sqlserver-docker.yaml:1-47](), [.github/workflows/release-sqlite-docker.yaml:1-47]()

## Trigger Mechanism

The CI/CD pipeline is triggered by Git tag pushes that match the semantic versioning pattern `v*.*.*`. This trigger is configured identically across all workflow files:

```yaml
on:
  push:
    tags:
      - v*.*.*
```

When a tag like `v1.2.3` is pushed to the repository, all five workflow files are triggered simultaneously, each building their respective database variant.

**Sources:** [.github/workflows/release-docker.yaml:3-6](), [.github/workflows/release-mysql-docker.yaml:3-6]()

## Database Variant Strategy

The pipeline uses a multi-branch strategy to support different database backends. Each database variant has its own dedicated branch and corresponding workflow:

| Database | Branch | Workflow File | Docker Tag Suffix |
|----------|--------|---------------|-------------------|
| PostgreSQL (Default) | `main` | `release-docker.yaml` | (none) |
| MySQL | `main-mysql` | `release-mysql-docker.yaml` | `-mysql` |
| PostgreSQL | `main-pgsql` | `release-pgsql-docker.yaml` | `-pgsql` |
| SQLite | `main-sqlite` | `release-sqlite-docker.yaml` | `-sqlite` |
| SQL Server | `main-sqlserver` | `release-sqlserver-docker.yaml` | `-sqlserver` |

Each workflow checks out its specific branch using the `ref` parameter in the `actions/checkout` action:

```yaml
- name: Checkout code
  uses: actions/checkout@v4
  with:
    ref: main-mysql  # Example for MySQL variant
```

**Sources:** [.github/workflows/release-mysql-docker.yaml:14-17](), [.github/workflows/release-pgsql-docker.yaml:14-17](), [.github/workflows/release-sqlserver-docker.yaml:14-17](), [.github/workflows/release-sqlite-docker.yaml:14-17]()

## Build Process Flow

```mermaid
graph LR
    subgraph "Version Extraction"
        GIT_TAG["Git Tag<br/>v1.2.3"]
        VERSION_SCRIPT["Shell Script<br/>Extract Version"]
        ENV_VAR["Environment Variable<br/>VERSION=1.2.3"]
    end
    
    subgraph "Docker Authentication"
        SECRETS["GitHub Secrets<br/>DOCKER_USERNAME<br/>DOCKER_PASSWORD"]
        LOGIN_ACTION["docker/login-action@v3<br/>Authenticate to Hub"]
    end
    
    subgraph "Multi-platform Build"
        BUILDX_SETUP["setup-buildx-action@v3<br/>Enable Multi-platform"]
        PLATFORMS["Target Platforms<br/>linux/amd64<br/>linux/arm64"]
        BUILD_PUSH["docker buildx build<br/>Build & Push"]
    end
    
    subgraph "Image Tagging"
        VERSION_TAG["dingdangdog/cashbook:1.2.3"]
        LATEST_TAG["dingdangdog/cashbook:latest"]
        VARIANT_TAGS["Database Variants<br/>-mysql, -pgsql, etc."]
    end
    
    GIT_TAG --> VERSION_SCRIPT
    VERSION_SCRIPT --> ENV_VAR
    
    SECRETS --> LOGIN_ACTION
    
    LOGIN_ACTION --> BUILDX_SETUP
    BUILDX_SETUP --> PLATFORMS
    PLATFORMS --> BUILD_PUSH
    
    ENV_VAR --> VERSION_TAG
    BUILD_PUSH --> VERSION_TAG
    BUILD_PUSH --> LATEST_TAG
    BUILD_PUSH --> VARIANT_TAGS
```

**Sources:** [.github/workflows/release-docker.yaml:17-43](), [.github/workflows/release-mysql-docker.yaml:19-46]()

## Version Extraction

Each workflow extracts the version number from the Git tag using shell scripts. The main workflow uses a more complex regex pattern:

```bash
VERSION=$(git describe --tags --always --match 'v*' | sed -n 's|^v\([0-9]*\.[0-9]*\.[0-9]*\)\(-.*\)\{0,1\}|\1|p')
```

While the database variant workflows use a simpler approach:

```bash
VERSION="${GITHUB_REF#refs/tags/v}"
```

The extracted version is stored as an environment variable `VERSION` for use in subsequent build steps.

**Sources:** [.github/workflows/release-docker.yaml:18-21](), [.github/workflows/release-mysql-docker.yaml:22-24]()

## Multi-platform Support

All workflows are configured to build Docker images for multiple CPU architectures using Docker Buildx:

- `linux/amd64` - Standard x86_64 architecture
- `linux/arm64` - ARM 64-bit architecture (for Apple Silicon, ARM servers)

The multi-platform build is accomplished through the `docker buildx build` command with the `--platform` flag:

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --tag dingdangdog/cashbook:${VERSION} \
  --tag dingdangdog/cashbook:latest \
  --push .
```

**Sources:** [.github/workflows/release-docker.yaml:30-40](), [.github/workflows/release-mysql-docker.yaml:32-43]()

## Docker Image Tagging Strategy

Each workflow creates multiple tags for the built images:

### Main Branch (PostgreSQL)
- `dingdangdog/cashbook:${VERSION}` (e.g., `1.2.3`)
- `dingdangdog/cashbook:latest`

### Database Variants
- `dingdangdog/cashbook:${VERSION}-mysql` (e.g., `1.2.3-mysql`)
- `dingdangdog/cashbook:latest-mysql`
- `dingdangdog/cashbook:${VERSION}-pgsql`
- `dingdangdog/cashbook:latest-pgsql`
- `dingdangdog/cashbook:${VERSION}-sqlite`
- `dingdangdog/cashbook:latest-sqlite`
- `dingdangdog/cashbook:${VERSION}-sqlserver`
- `dingdangdog/cashbook:latest-sqlserver`

This tagging strategy allows users to pull either specific versions or the latest version of any database variant.

**Sources:** [.github/workflows/release-docker.yaml:38-40](), [.github/workflows/release-mysql-docker.yaml:41-43]()

## Security and Authentication

The workflows use GitHub Secrets for secure authentication to Docker Hub:

- `DOCKER_USERNAME` - Docker Hub username
- `DOCKER_PASSWORD` - Docker Hub access token or password

These secrets are configured in the repository's GitHub Actions environment named `docker_hub`, which is referenced in each workflow job:

```yaml
jobs:
  docker_build:
    environment: docker_hub
```

**Sources:** [.github/workflows/release-docker.yaml:10](), [.github/workflows/release-docker.yaml:23-27]()

## Cleanup and Maintenance

Each workflow includes a cleanup step to remove unused Docker images and free up runner disk space:

```bash
docker system prune -af
```

This command removes all unused containers, networks, images, and build cache, helping to prevent disk space issues on the GitHub Actions runners.

**Sources:** [.github/workflows/release-docker.yaml:42-43](), [.github/workflows/release-mysql-docker.yaml:45-46]()

## Workflow Execution Environment

All workflows run on `ubuntu-latest` GitHub Actions runners and require the `docker_hub` environment for accessing Docker Hub credentials. The workflows execute in parallel when triggered by the same tag push, allowing for simultaneous builds of all database variants.

**Sources:** [.github/workflows/release-docker.yaml:10-11](), [.github/workflows/release-mysql-docker.yaml:10-11]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/other.yml](.github/ISSUE_TEMPLATE/other.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)

</details>



This document outlines the processes and guidelines for contributing to the Cashbook project, including issue reporting, feature requests, and community engagement. It covers the structured issue templates, community contact methods, and development workflow expectations.

For information about setting up a development environment, see [Development Setup](#7.1). For details about the automated build and deployment processes, see [CI/CD Pipeline](#7.2).

## Issue Reporting Process

The Cashbook project uses structured GitHub issue templates to maintain consistency and ensure all necessary information is provided. All issue types follow a standardized YAML-based template system that validates required fields and provides clear guidance to contributors.

### Issue Workflow

```mermaid
graph TD
    CONTRIBUTOR["Contributor"] --> ISSUE_SELECT["Select Issue Type"]
    ISSUE_SELECT --> BUG["Bug Report Template"]
    ISSUE_SELECT --> QUESTION["Question Template"] 
    ISSUE_SELECT --> FEATURE["Feature Request Template"]
    ISSUE_SELECT --> OTHER["Other Issues Template"]
    
    BUG --> BUG_FORM["Fill Bug Report Form"]
    QUESTION --> QUESTION_FORM["Fill Question Form"]
    FEATURE --> FEATURE_FORM["Fill Feature Request Form"]
    OTHER --> OTHER_FORM["Fill Other Issues Form"]
    
    BUG_FORM --> VALIDATION["Template Validation"]
    QUESTION_FORM --> VALIDATION
    FEATURE_FORM --> VALIDATION
    OTHER_FORM --> VALIDATION
    
    VALIDATION --> SUBMIT["Submit Issue"]
    SUBMIT --> TRIAGE["Issue Triage"]
    TRIAGE --> MAINTAINER_REVIEW["Maintainer Review"]
    
    MAINTAINER_REVIEW --> RESOLVE["Resolution"]
    MAINTAINER_REVIEW --> COMMUNITY_HELP["Community Assistance"]
    COMMUNITY_HELP --> QQ_GROUP["Official QQ Group"]
```

Sources: [.github/ISSUE_TEMPLATE/*]()

## Issue Types and Templates

The project maintains four distinct issue templates, each designed for specific types of contributions and inquiries.

### Bug Report Template

The bug report template ensures comprehensive information collection for effective troubleshooting:

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| 问题概述 (Problem Overview) | textarea | Yes | Brief description of the issue |
| 环境信息 (Environment Info) | textarea | Yes | System details, deployment method, version |
| 截图/录屏/日志 (Screenshots/Logs) | textarea | No | Visual evidence and error logs |
| 复现步骤 (Reproduction Steps) | textarea | No | Detailed steps, expected vs actual results |

### Question Template

Designed for new users seeking help with setup, configuration, or usage:

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| 问题描述 (Problem Description) | textarea | Yes | Detailed question with error information |
| 其他说明 (Additional Notes) | textarea | No | Supplementary information |

### Feature Request Template

Structured approach for proposing new functionality:

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| 详细描述 (Detailed Description) | textarea | No | Feature specification and UI design |
| 理由 (Rationale) | textarea | No | Justification and benefits |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-45](), [.github/ISSUE_TEMPLATE/question.yml:1-17](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-15]()

## Issue Template Configuration

The project's issue template system is configured to prevent blank issues and provide alternative contact methods for community support.

### Template Structure

```mermaid
graph LR
    CONFIG["config.yml"] --> BLANK_DISABLED["blank_issues_enabled: false"]
    CONFIG --> CONTACT_LINKS["contact_links"]
    
    CONTACT_LINKS --> QQ_LINK["QQ Group Link"]
    QQ_LINK --> QQ_ID["Group ID: 564081656"]
    
    TEMPLATES["Issue Templates"] --> BUG_YML["bug_report.yml"]
    TEMPLATES --> QUESTION_YML["question.yml"]
    TEMPLATES --> FEATURE_YML["feature_request.yml"]
    TEMPLATES --> OTHER_YML["other.yml"]
    
    BUG_YML --> BUG_LABEL["Label: bug"]
    QUESTION_YML --> QUESTION_LABEL["Label: question"]
    FEATURE_YML --> ENHANCEMENT_LABEL["Label: enhancement"]
    OTHER_YML --> OTHER_LABEL["Label: other"]
```

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-6]()

## Community Contact and Support

### Official QQ Group

The primary community support channel is the official QQ group:

- **Group Name**: Cashbook交流群
- **Group ID**: 564081656
- **Join Link**: https://qm.qq.com/q/nmaDsy62jI

This group serves as the main venue for:
- Real-time community support
- General discussions about Cashbook
- Feature discussions and feedback
- User assistance and troubleshooting

### Issue Labels and Categorization

The project uses a systematic labeling approach for issue management:

| Label | Purpose | Template |
|-------|---------|----------|
| `bug` | Software defects and errors | Bug Report |
| `question` | User inquiries and help requests | Question |
| `enhancement` | Feature requests and improvements | Feature Request |
| `other` | Miscellaneous issues | Other |

Sources: [.github/ISSUE_TEMPLATE/config.yml:3-5]()

## Development Contribution Guidelines

### Issue Reporting Best Practices

When reporting issues, contributors should:

1. **Use Appropriate Templates**: Select the correct issue template based on the type of contribution
2. **Provide Complete Information**: Fill all required fields in the selected template
3. **Include Environmental Details**: Specify OS, deployment method, Cashbook version, and browser information
4. **Attach Supporting Evidence**: Include screenshots, screen recordings, or log files when applicable
5. **Detail Reproduction Steps**: Provide step-by-step instructions to reproduce the issue

### Template Validation Requirements

Each issue template includes validation rules enforced by GitHub:

```mermaid
graph TD
    TEMPLATE_SUBMIT["Template Submission"] --> REQUIRED_CHECK["Required Field Validation"]
    REQUIRED_CHECK --> PASS["Validation Pass"]
    REQUIRED_CHECK --> FAIL["Validation Fail"]
    
    PASS --> ISSUE_CREATED["Issue Created"]
    FAIL --> ERROR_MESSAGE["Error Message Display"]
    ERROR_MESSAGE --> FORM_CORRECTION["User Corrects Form"]
    FORM_CORRECTION --> REQUIRED_CHECK
    
    ISSUE_CREATED --> AUTO_LABEL["Automatic Label Assignment"]
    AUTO_LABEL --> TRIAGE_QUEUE["Issue Triage Queue"]
```

### Required Information Standards

**For Bug Reports:**
- Detailed problem description
- Complete environment specification including server OS, deployment method, Cashbook version, and browser version
- Visual evidence (screenshots or recordings) when applicable
- Reproduction steps with expected vs actual results

**For Questions:**
- Comprehensive problem description with specific error information
- Context about attempted solutions

**For Feature Requests:**
- Detailed feature specification including proposed UI design
- Clear rationale explaining the benefits and use cases

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:10-11](), [.github/ISSUE_TEMPLATE/question.yml:10-11](), [.github/ISSUE_TEMPLATE/other.yml:10-11]()

## Contribution Workflow

### Pre-Contribution Checklist

Before contributing to Cashbook:

1. Review existing issues to avoid duplicates
2. Join the official QQ group for community discussions
3. Set up the development environment following [Development Setup](#7.1)
4. Understand the CI/CD pipeline documented in [CI/CD Pipeline](#7.2)

### Issue Resolution Process

The project maintainers follow a structured approach to issue resolution:

1. **Triage**: Initial assessment and labeling of new issues
2. **Discussion**: Community engagement and clarification requests
3. **Resolution**: Implementation of fixes or feature development
4. **Verification**: Testing and validation of proposed solutions
5. **Closure**: Final resolution and documentation updates

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-6](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-45](), [.github/ISSUE_TEMPLATE/question.yml:1-17](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-15](), [.github/ISSUE_TEMPLATE/other.yml:1-12]()