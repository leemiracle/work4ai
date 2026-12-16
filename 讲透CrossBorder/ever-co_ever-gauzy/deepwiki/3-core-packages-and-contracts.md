<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 3 Core Packages and Contracts · fetched 2026-11-17 -->

# Core Packages and Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/contracts/src/index.ts](packages/contracts/src/index.ts)

</details>



This page documents the foundational packages that form the backbone of the Ever Gauzy platform. These packages provide shared TypeScript interfaces, backend framework infrastructure, desktop functionality, and UI building blocks used across all applications in the monorepo. For information about the plugin architecture and extensions, see [Integrations and Extensions](#11).

---

## Package Organization

The core packages are organized into distinct functional layers, each serving a specific architectural purpose within the monorepo.

### Foundation Layer

The foundation layer consists of packages that provide cross-cutting concerns shared by both frontend and backend code:

| Package | Description | Primary Dependencies |
|---------|-------------|---------------------|
| `@gauzy/contracts` | TypeScript interfaces and type definitions | None (foundation) |
| `@gauzy/constants` | Shared constant values and enums | None (foundation) |
| `@gauzy/config` | Configuration management utilities | `@gauzy/common` |
| `@gauzy/common` | Common utilities and helpers | `@gauzy/contracts` |
| `@gauzy/utils` | Utility functions | `@gauzy/contracts` |

### Backend Layer

The backend layer provides the NestJS-based framework and authentication services:

| Package | Description | Primary Dependencies |
|---------|-------------|---------------------|
| `@gauzy/core` | Main backend framework with NestJS modules | `@gauzy/contracts`, `@gauzy/config`, `@gauzy/constants`, `@gauzy/auth`, `@gauzy/plugin` |
| `@gauzy/auth` | Authentication and authorization services | `@gauzy/contracts`, `@gauzy/common` |
| `@gauzy/plugin` | Plugin framework for extensibility | `@gauzy/contracts`, `@gauzy/config` |

### UI Layer

The UI layer provides Angular components and services for building user interfaces:

| Package | Description | Primary Dependencies |
|---------|-------------|---------------------|
| `@gauzy/ui-core` | Core UI components and utilities | `@gauzy/contracts`, `@gauzy/constants`, `@gauzy/ui-config` |
| `@gauzy/ui-auth` | Authentication UI components | `@gauzy/contracts`, `@gauzy/ui-config`, `@gauzy/ui-core` |
| `@gauzy/ui-config` | UI configuration services | `@gauzy/contracts` |

### Desktop Layer

The desktop layer provides Electron-specific functionality for desktop applications:

| Package | Description | Primary Dependencies |
|---------|-------------|---------------------|
| `@gauzy/desktop-core` | Desktop core logic and IPC | `@gauzy/contracts`, `@gauzy/common` |
| `@gauzy/desktop-lib` | Desktop libraries and utilities | `@gauzy/contracts`, `@gauzy/desktop-core` |
| `@gauzy/desktop-window` | Window management for Electron | `@gauzy/desktop-core` |
| `@gauzy/desktop-activity` | Activity tracking functionality | `@gauzy/desktop-core`, `@gauzy/contracts` |
| `@gauzy/desktop-ui-lib` | Desktop UI components (Angular) | `@gauzy/ui-core`, `@gauzy/contracts`, `@gauzy/ui-config` |

**Sources:** [packages/core/package.json:1-252](), [packages/ui-core/package.json:1-143](), [packages/desktop-ui-lib/package.json:1-100](), [apps/desktop/src/package.json:1-242]()

---

## Core Package Dependency Graph

```mermaid
graph TB
    subgraph "Foundation Packages"
        contracts["@gauzy/contracts<br/>TypeScript Interfaces"]
        constants["@gauzy/constants<br/>Shared Constants"]
        common["@gauzy/common<br/>Common Utilities"]
        config["@gauzy/config<br/>Configuration"]
        utils["@gauzy/utils<br/>Utility Functions"]
    end
    
    subgraph "Backend Packages"
        core["@gauzy/core<br/>NestJS Framework"]
        auth["@gauzy/auth<br/>Authentication"]
        plugin["@gauzy/plugin<br/>Plugin System"]
    end
    
    subgraph "UI Packages"
        uiCore["@gauzy/ui-core<br/>UI Components"]
        uiAuth["@gauzy/ui-auth<br/>Auth UI"]
        uiConfig["@gauzy/ui-config<br/>UI Config"]
    end
    
    subgraph "Desktop Packages"
        desktopCore["@gauzy/desktop-core<br/>Desktop Logic"]
        desktopLib["@gauzy/desktop-lib<br/>Desktop Libraries"]
        desktopWindow["@gauzy/desktop-window<br/>Window Management"]
        desktopActivity["@gauzy/desktop-activity<br/>Activity Tracking"]
        desktopUILib["@gauzy/desktop-ui-lib<br/>Desktop UI Components"]
    end
    
    subgraph "Applications"
        apiApp["apps/api<br/>API Application"]
        gauzyApp["apps/gauzy<br/>Web Application"]
        desktopApp["apps/desktop<br/>Desktop Application"]
    end
    
    common --> contracts
    config --> common
    utils --> contracts
    
    auth --> contracts
    auth --> common
    plugin --> contracts
    plugin --> config
    
    core --> contracts
    core --> constants
    core --> config
    core --> auth
    core --> plugin
    core --> common
    core --> utils
    
    uiConfig --> contracts
    uiCore --> contracts
    uiCore --> constants
    uiCore --> uiConfig
    uiAuth --> contracts
    uiAuth --> uiConfig
    uiAuth --> uiCore
    
    desktopCore --> contracts
    desktopCore --> common
    desktopLib --> contracts
    desktopLib --> desktopCore
    desktopWindow --> desktopCore
    desktopActivity --> desktopCore
    desktopActivity --> contracts
    desktopUILib --> uiCore
    desktopUILib --> contracts
    desktopUILib --> uiConfig
    
    apiApp --> core
    gauzyApp --> uiCore
    gauzyApp --> uiAuth
    desktopApp --> core
    desktopApp --> desktopCore
    desktopApp --> desktopLib
    desktopApp --> desktopWindow
    desktopApp --> desktopUILib
```

**Sources:** [package.json:1-400](), [packages/core/package.json:35-189](), [packages/ui-core/package.json:26-109](), [apps/gauzy/package.json:25-159](), [apps/desktop/src/package.json:125-198]()

---

## @gauzy/contracts: Data Models and Type Definitions

The `@gauzy/contracts` package serves as the single source of truth for TypeScript interfaces and types shared between frontend and backend code. This package has zero dependencies, making it the foundation of the entire type system.

### Key Interface Categories

The contracts package defines interfaces for all major domain entities:

**Organization and Tenant Management:**
- `IOrganization` - Multi-tenant organization structure
- `ITenant` - Tenant configuration and settings
- `IOrganizationSetting` - Organization-specific settings

**Employee and User Management:**
- `IEmployee` - Employee profiles and metadata
- `IUser` - User authentication and account data
- `IRole` - Permission-based role definitions

**Time Tracking:**
- `ITimeLog` - Time tracking entries
- `ITimeSlot` - Time slot aggregations
- `IActivity` - User activity data
- `IScreenshot` - Screenshot metadata

**Financial Operations:**
- `IInvoice` - Invoice structure and line items
- `IExpense` - Expense tracking
- `IIncome` - Income recording
- `IPayment` - Payment transactions

**Project Management:**
- `IProject` - Project definitions
- `ITask` - Task tracking
- `ISprint` - Sprint management

**Recruitment:**
- `ICandidate` - Candidate profiles
- `IProposal` - Job proposals
- `IJobPost` - Job postings

### Shared Enums and Constants

The contracts package also defines enums used across the application:

```typescript
// Example enum structure (not actual code)
export enum TimeLogType {
    TRACKED = 'TRACKED',
    MANUAL = 'MANUAL',
    IDLE = 'IDLE',
    RESUMED = 'RESUMED'
}

export enum PermissionsEnum {
    ADMIN_DASHBOARD_VIEW = 'ADMIN_DASHBOARD_VIEW',
    ORG_EMPLOYEES_VIEW = 'ORG_EMPLOYEES_VIEW',
    // ... additional permissions
}
```

### Usage in Applications

Both frontend and backend code import interfaces from `@gauzy/contracts`:

**Backend Usage:**
The `@gauzy/core` package imports these interfaces to define entity classes and service method signatures. TypeORM entities extend these interfaces to ensure database schema alignment with the type system.

**Frontend Usage:**
Angular applications and components import these interfaces to type HTTP responses, form models, and component state.

**Sources:** [packages/core/package.json:48](), [apps/gauzy/package.json:56](), [apps/desktop/src/package.json:132]()

---

## @gauzy/core: Backend Framework

The `@gauzy/core` package is the central backend framework built on NestJS. It provides the complete server-side infrastructure including database access, business logic, API endpoints, and integration capabilities.

### Core Architecture

```mermaid
graph TB
    subgraph "NestJS Modules"
        coreModule["CoreModule<br/>Root Module"]
        authModule["AuthModule<br/>JWT/Passport"]
        dbModule["DatabaseModule<br/>TypeORM/MikroORM"]
        ormModule["TypeOrmModule<br/>Entity Registration"]
        mikroModule["MikroOrmModule<br/>Alternative ORM"]
    end
    
    subgraph "Service Layer"
        crudService["BaseCRUD Service<br/>Generic Operations"]
        tenantService["TenantAwareCrudService<br/>Multi-tenancy"]
        employeeService["EmployeeService"]
        invoiceService["InvoiceService"]
        timesheetService["TimesheetService"]
        expenseService["ExpenseService"]
    end
    
    subgraph "Entity Layer"
        baseEntity["BaseEntity<br/>id, createdAt, updatedAt"]
        tenantEntity["TenantBaseEntity<br/>+ tenantId"]
        orgEntity["TenantOrganizationBaseEntity<br/>+ organizationId"]
        employee["Employee Entity"]
        invoice["Invoice Entity"]
        timeLog["TimeLog Entity"]
    end
    
    subgraph "Database Drivers"
        postgres["PostgreSQL Driver"]
        mysql["MySQL Driver"]
        sqlite["SQLite/LibSQL Driver"]
        betterSqlite["better-sqlite3"]
        libsql["libsql Client"]
    end
    
    coreModule --> authModule
    coreModule --> dbModule
    dbModule --> ormModule
    dbModule --> mikroModule
    
    ormModule --> baseEntity
    baseEntity --> tenantEntity
    tenantEntity --> orgEntity
    orgEntity --> employee
    orgEntity --> invoice
    orgEntity --> timeLog
    
    crudService --> tenantService
    tenantService --> employeeService
    tenantService --> invoiceService
    tenantService --> timesheetService
    tenantService --> expenseService
    
    dbModule --> postgres
    dbModule --> mysql
    dbModule --> sqlite
    sqlite --> betterSqlite
    sqlite --> libsql
```

**Sources:** [packages/core/package.json:35-189]()

### Key Dependencies

The `@gauzy/core` package includes extensive backend dependencies:

**NestJS Framework:**
- `@nestjs/common` - Core NestJS decorators and utilities
- `@nestjs/core` - NestJS application context
- `@nestjs/platform-express` - Express integration
- `@nestjs/typeorm` - TypeORM integration
- `@nestjs/passport` - Authentication strategies
- `@nestjs/jwt` - JWT token management
- `@nestjs/cqrs` - CQRS pattern support
- `@nestjs/graphql` - GraphQL API support
- `@nestjs/microservices` - Microservices communication

**Database and ORM:**
- `typeorm` - Primary ORM for SQL databases
- `@mikro-orm/core` - Alternative ORM implementation
- `@mikro-orm/postgresql` - PostgreSQL driver
- `@mikro-orm/mysql` - MySQL driver
- `@mikro-orm/better-sqlite` - SQLite driver
- `knex` - Query builder
- `pg` - PostgreSQL client
- `mysql2` - MySQL client
- `better-sqlite3` - SQLite native bindings
- `libsql` - LibSQL/Turso support

**Authentication:**
- `passport` - Authentication middleware
- `passport-jwt` - JWT strategy
- `jsonwebtoken` - JWT token generation
- `bcrypt` - Password hashing

**Utilities:**
- `class-validator` - DTO validation
- `class-transformer` - Object transformation
- `rxjs` - Reactive programming
- `moment` - Date manipulation
- `uuid` - Unique ID generation

**Sources:** [packages/core/package.json:35-189]()

### Multi-Tenancy Implementation

The core package implements multi-tenancy through base entity classes:

**BaseEntity** - Provides core fields like `id`, `createdAt`, `updatedAt`, `isActive`, `isArchived`

**TenantBaseEntity** - Extends `BaseEntity` and adds `tenantId` field for tenant isolation

**TenantOrganizationBaseEntity** - Extends `TenantBaseEntity` and adds `organizationId` for organization-level data segregation

All domain entities extend one of these base classes to inherit multi-tenancy behavior automatically.

### Service Layer Patterns

Services in `@gauzy/core` follow these patterns:

**CRUD Services** - Extend from `TenantAwareCrudService` or `CrudService` base classes, providing standard create, read, update, delete operations with automatic tenant filtering

**Query Builders** - Use TypeORM QueryBuilder or MikroORM EntityManager for complex queries

**Pagination** - Support server-side pagination via `IPagination` interface with `items` and `total` properties

**Transaction Management** - Use decorators like `@Transaction()` for atomic operations

**Sources:** [packages/core/package.json:1-252]()

---

## Desktop Core Packages

The desktop packages provide Electron-specific functionality for running the Gauzy platform as standalone desktop applications.

### Desktop Package Architecture

```mermaid
graph TB
    subgraph "@gauzy/desktop-core"
        ipc["IPC Communication<br/>Main-Renderer Bridge"]
        localStore["LocalStore<br/>electron-store"]
        serverConfig["Server Configuration<br/>API URLs"]
        appState["Application State<br/>Settings Management"]
    end
    
    subgraph "@gauzy/desktop-lib"
        migrations["Database Migrations<br/>Knex Schema"]
        localDb["Local Database<br/>SQLite/LibSQL"]
        offlineQueue["Offline Queue<br/>Data Synchronization"]
    end
    
    subgraph "@gauzy/desktop-window"
        windowManager["WindowManager<br/>BrowserWindow Creation"]
        trayManager["TrayManager<br/>System Tray Integration"]
        menuBuilder["MenuBuilder<br/>Application Menus"]
    end
    
    subgraph "@gauzy/desktop-activity"
        activityWatcher["ActivityWatcher<br/>Keyboard/Mouse Events"]
        screenshotCapture["ScreenshotCapture<br/>screenshot-desktop"]
        idleDetection["IdleDetection<br/>User Idle Time"]
    end
    
    subgraph "@gauzy/desktop-ui-lib"
        timeTrackerComponent["TimeTrackerComponent<br/>Angular Component"]
        settingsComponent["SettingsComponent<br/>Configuration UI"]
        screenshotViewer["ScreenshotViewer<br/>Image Gallery"]
    end
    
    subgraph "Electron Main Process"
        electronMain["Main Process<br/>Node.js Runtime"]
        autoUpdater["AutoUpdater<br/>electron-updater"]
        autoLaunch["AutoLaunch<br/>Startup Integration"]
    end
    
    subgraph "Electron Renderer Process"
        angularApp["Angular Application<br/>Renderer Process"]
        electronAPI["Electron API<br/>Context Bridge"]
    end
    
    electronMain --> ipc
    electronMain --> windowManager
    electronMain --> trayManager
    electronMain --> autoUpdater
    electronMain --> autoLaunch
    electronMain --> localStore
    
    ipc --> electronAPI
    electronAPI --> angularApp
    angularApp --> timeTrackerComponent
    angularApp --> settingsComponent
    
    localStore --> serverConfig
    localStore --> appState
    
    localDb --> migrations
    activityWatcher --> screenshotCapture
    activityWatcher --> idleDetection
    
    offlineQueue --> localDb
    timeTrackerComponent --> ipc
```

**Sources:** [packages/desktop-window/package.json:1-56](), [packages/desktop-ui-lib/package.json:1-100](), [apps/desktop/src/package.json:1-242]()

### @gauzy/desktop-core

The `@gauzy/desktop-core` package provides the foundational logic for desktop applications, including:

**IPC Communication** - Defines IPC channel names and message structures for communication between Electron main and renderer processes

**LocalStore** - Wrapper around `electron-store` for persistent settings storage (server URL, authentication tokens, timer settings)

**Server Configuration** - Manages API endpoint configuration, supporting both remote servers and embedded local API

**Application State** - Maintains global application state shared across windows

**Key Dependencies:**
- `@electron/remote` - Main process access from renderer
- `@gauzy/contracts` - Type definitions
- `@gauzy/common` - Shared utilities

**Sources:** [packages/desktop-window/package.json:29-34](), [apps/desktop/src/package.json:135-141]()

### @gauzy/desktop-lib

The `@gauzy/desktop-lib` package handles local database operations:

**Database Migrations** - Knex-based schema migrations for local SQLite database

**Local Database** - SQLite/LibSQL database for offline data storage

**Offline Queue** - Queue system for syncing time logs and activities when internet connectivity is restored

**Key Dependencies:**
- `knex` - Query builder and migrations
- `libsql` - LibSQL client for Turso integration
- `better-sqlite3` - Native SQLite bindings

**Sources:** [apps/desktop/src/package.json:175-178]()

### @gauzy/desktop-window

The `@gauzy/desktop-window` package manages Electron window lifecycle:

**WindowManager** - Creates and manages `BrowserWindow` instances

**TrayManager** - System tray integration with context menus

**MenuBuilder** - Constructs application menu bar

**Key Dependencies:**
- `@electron/remote` - Remote module access
- `@gauzy/desktop-core` - Core desktop logic
- `electron-log` - Logging
- `electron-store` - Settings persistence

**Sources:** [packages/desktop-window/package.json:1-56]()

### @gauzy/desktop-activity

The `@gauzy/desktop-activity` package tracks user activity:

**ActivityWatcher** - Monitors keyboard and mouse events to detect user activity levels

**ScreenshotCapture** - Captures periodic screenshots using the `screenshot-desktop` library

**IdleDetection** - Detects when user becomes idle to pause time tracking automatically

**Sources:** [apps/desktop/src/package.json:136]()

### @gauzy/desktop-ui-lib

The `@gauzy/desktop-ui-lib` package provides Angular UI components specific to desktop applications:

**TimeTrackerComponent** - Main timer interface with start/stop buttons, project/task selection

**SettingsComponent** - Configuration UI for server settings, timer preferences, screenshot frequency

**ScreenshotViewer** - Gallery interface for viewing captured screenshots

**Key Dependencies:**
- `@gauzy/ui-core` - Core UI components
- `@gauzy/contracts` - Type definitions
- `@angular/common`, `@angular/core` - Angular framework
- `@nebular/theme` - UI component library
- `@datorama/akita` - State management

**Sources:** [packages/desktop-ui-lib/package.json:1-100]()

---

## UI Core Packages

The UI packages provide reusable Angular components and services for building web and desktop interfaces.

### @gauzy/ui-core

The `@gauzy/ui-core` package is the central UI library containing shared components, services, directives, and pipes used across all Angular applications.

**Component Categories:**

**Layout Components:**
- Header, sidebar, footer components
- Page layouts and shells
- Navigation menus

**Form Components:**
- Input components with validation
- Select dropdowns with search
- Date/time pickers
- File upload components

**Data Display:**
- Smart tables with server-side pagination
- Charts and graphs integration (Chart.js, ng2-charts)
- Card grid layouts
- Avatar display

**Domain-Specific Components:**
- Project selector
- Task selector  
- Employee selector
- Organization selector
- Date range picker

**Key Dependencies:**
- `@angular/common`, `@angular/core` - Angular framework
- `@nebular/theme` - UI component library with Eva Design System
- `@ng-select/ng-select` - Advanced select component
- `angular2-smart-table` - Data table component
- `chart.js`, `ng2-charts` - Charting libraries
- `@datorama/akita` - State management
- `@ngx-translate/core` - Internationalization
- `moment` - Date manipulation
- `leaflet`, `@bluehalo/ngx-leaflet` - Map integration

**Services:**

**Store Service** - Global state management using Akita, providing observables for:
- `user$` - Current authenticated user
- `selectedOrganization$` - Active organization
- `selectedEmployee$` - Active employee context

**API Services** - HTTP clients for backend communication with type-safe interfaces

**Sources:** [packages/ui-core/package.json:1-143]()

### @gauzy/ui-auth

The `@gauzy/ui-auth` package provides authentication UI components:

**Components:**
- Login form
- Registration form
- Password reset form
- Email confirmation

**Services:**
- `AuthService` - Authentication state management
- `AuthGuard` - Route protection
- `TokenInterceptor` - JWT token injection

**Key Dependencies:**
- `@gauzy/ui-core` - Core UI components
- `@nebular/auth` - Nebular authentication module
- `ngx-cookie-service` - Cookie management
- `ngx-permissions` - Permission-based access control

**Sources:** [packages/ui-auth/package.json:1-64]()

### @gauzy/ui-config

The `@gauzy/ui-config` package manages UI configuration and environment settings:

**Features:**
- Environment configuration loading
- Feature flag management
- Theme configuration
- API endpoint configuration

**Sources:** [packages/ui-core/package.json:58]()

---

## Build and Distribution

### Package Build Process

Each package has build scripts defined in its `package.json`:

**Development Build:**
```bash
yarn lib:build
```

**Production Build:**
```bash
yarn lib:build:prod
```

**Watch Mode:**
```bash
yarn lib:watch
```

Packages are built using NX build orchestration, which handles:
- TypeScript compilation
- Dependency resolution
- Build caching
- Parallel builds

### Package Resolution in Desktop Applications

Desktop applications use `file:` protocol dependencies to reference built packages:

```json
{
  "dependencies": {
    "@gauzy/core": "file:../../../dist/packages/core",
    "@gauzy/contracts": "file:../../../dist/packages/contracts",
    "@gauzy/desktop-core": "file:../../../dist/packages/desktop-core"
  }
}
```

This approach ensures desktop applications bundle the exact built versions of packages during the Electron build process.

**Sources:** [apps/desktop/src/package.json:129-162](), [apps/server/src/package.json:131-164]()

### Package Output Structure

Built packages are output to `dist/packages/<package-name>` with the following structure:

```
dist/packages/core/
├── src/
│   ├── index.js           # Compiled JavaScript
│   ├── index.d.ts         # Type definitions
│   └── ...                # Module structure
├── package.json           # Package metadata
└── README.md             # Documentation
```

**Sources:** [packages/core/package.json:21-22]()

---

## Cross-Package Communication Patterns

### Type Sharing via @gauzy/contracts

All packages import types from `@gauzy/contracts` to ensure type consistency:

**Backend Example:**
```typescript
// In @gauzy/core
import { IEmployee, ITimeLog } from '@gauzy/contracts';

export class TimesheetService {
  async createTimeLog(input: ITimeLog): Promise<ITimeLog> {
    // Implementation
  }
}
```

**Frontend Example:**
```typescript
// In @gauzy/ui-core
import { IEmployee } from '@gauzy/contracts';

export class EmployeeSelectorComponent {
  selectedEmployee: IEmployee;
}
```

### Configuration Sharing via @gauzy/config

Configuration utilities are shared through `@gauzy/config`:

**Environment Variable Access:**
- Database connection strings
- API endpoints
- Feature flags
- OAuth credentials

**Sources:** [packages/core/package.json:46]()

### Common Utilities via @gauzy/common and @gauzy/utils

Shared utility functions are centralized in `@gauzy/common` and `@gauzy/utils`:

**@gauzy/common** - General-purpose utilities used by multiple packages

**@gauzy/utils** - Specific utility functions for data transformation and validation

**Sources:** [packages/core/package.json:45,50]()

---

