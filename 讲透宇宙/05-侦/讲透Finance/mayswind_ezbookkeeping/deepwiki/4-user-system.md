<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 4 User System · fetched 2026-11-12 -->

# User System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/user_data.go](cmd/user_data.go)
- [pkg/api/data_managements.go](pkg/api/data_managements.go)
- [pkg/api/users.go](pkg/api/users.go)
- [pkg/cli/user_data.go](pkg/cli/user_data.go)
- [pkg/models/user.go](pkg/models/user.go)
- [pkg/services/users.go](pkg/services/users.go)
- [src/models/user.ts](src/models/user.ts)
- [src/stores/user.ts](src/stores/user.ts)
- [src/views/base/SignupPageBase.ts](src/views/base/SignupPageBase.ts)

</details>



## Purpose and Scope

The User System manages all aspects of user accounts in ezBookkeeping, including registration, authentication, profile management, data operations, and security features [pkg/models/user.go:90-128](), [pkg/services/users.go:30-57](). This document provides a high-level overview of the user subsystem architecture and how frontend components, backend services, and CLI administrative tools coordinate [pkg/api/users.go:21-47](), [pkg/cli/user_data.go:23-50]().

As a parent page, this document introduces sub-topics concisely and links to detailed child pages:
- [Authentication and Authorization](#4.1) — Authentication flows, internal auth, OAuth2, 2FA, and application lock mechanisms
- [User Profile Management](#4.2) — User profile settings including language, currency, timezone, and display preferences
- [User Data Management](#4.3) — Data export, statistics viewing, and data clearing operations with security confirmations
- [Avatar Management](#4.4) — Avatar upload, storage, and display system including cache-busting mechanisms
- [Feature Restrictions and Permissions](#4.5) — Feature restriction system allowing granular control over user capabilities
- [Session and Token Management](#4.6) — JWT token lifecycle, refresh mechanisms, API/MCP tokens, and session revocation
- [Security Settings](#4.7) — Security features including PIN codes, WebAuthn, two-factor authentication, and application lock
- [Cloud Settings Sync](#4.8) — Cloud settings synchronization persisting user preferences across devices via the server

Sources: [pkg/models/user.go:90-128](), [pkg/services/users.go:30-57]()

## User Data Model

The user data model covers authentication credentials, regional preferences, and formatting options. The core entity is defined by the `models.User` struct [pkg/models/user.go:90-128]().

**Core User Model (`models.User`)**
[pkg/models/user.go:90-128]()

The `User` struct contains:
- **Authentication fields**: `Uid`, `Username`, `Email`, `Password`, `Salt`, `EmailVerified`, `Disabled`, `Deleted` [pkg/models/user.go:91-96](), [pkg/models/user.go:121-123]()
- **Profile fields**: `Nickname`, `CustomAvatarType`, `DefaultAccountId`, `TransactionEditScope` [pkg/models/user.go:94-100]()
- **Localization settings**: `Language`, `DefaultCurrency`, `FirstDayOfWeek`, `FiscalYearStart` [pkg/models/user.go:101-104]()
- **Display preferences**: Calendar, date, time, currency, numeral system, and coordinate display types [pkg/models/user.go:105-117]()
- **UI customization**: `ExpenseAmountColor`, `IncomeAmountColor` [pkg/models/user.go:118-119]()
- **Security & Restrictions**: `FeatureRestriction` [pkg/models/user.go:120-120]()
- **Timestamps**: `CreatedUnixTime`, `UpdatedUnixTime`, `DeletedUnixTime`, `LastLoginUnixTime` [pkg/models/user.go:124-127]()

**Transaction Edit Scope**
The `TransactionEditScope` enum restricts transaction modification rights based on time windows [pkg/models/user.go:16-25]():

| Scope Type | Description | Value |
|------------|-------------|-------|
| `TRANSACTION_EDIT_SCOPE_NONE` | Cannot edit any transactions | 0 |
| `TRANSACTION_EDIT_SCOPE_ALL` | Can edit all transactions | 1 |
| `TRANSACTION_EDIT_SCOPE_TODAY_OR_LATER` | Only today and future | 2 |
| `TRANSACTION_EDIT_SCOPE_LAST_24H_OR_LATER` | Last 24 hours and future | 3 |
| `TRANSACTION_EDIT_SCOPE_THIS_WEEK_OR_LATER` | Current week and future | 4 |
| `TRANSACTION_EDIT_SCOPE_THIS_MONTH_OR_LATER` | Current month and future | 5 |
| `TRANSACTION_EDIT_SCOPE_THIS_YEAR_OR_LATER` | Current year and future | 6 |
| `TRANSACTION_EDIT_SCOPE_LAST_RECONCILED_TIME_OR_LATER` | Based on account reconciliation | 7 |

Sources: [pkg/models/user.go:16-51](), [pkg/models/user.go:90-128]()

## System Architecture Overview

User management integrates reactive Pinia stores in the frontend with robust service layers and database entities in the backend [pkg/api/users.go:21-47](), [pkg/services/users.go:30-57]().

Title: "User System Component Interaction"
```mermaid
graph TB
    subgraph "Frontend Layer (Natural Language Space)"
        DesktopUI["DesktopUI"]
        MobileUI["MobileUI"]
        UserStore["useUserStore"]
    end
    
    subgraph "Backend API Layer (Code Entity Space)"
        UsersApi["UsersApi"]
        DataMgmtApi["DataManagementsApi"]
    end
    
    subgraph "Service Layer (Code Entity Space)"
        UserService["UserService"]
        TokenService["TokenService"]
        AccountService["AccountService"]
    end
    
    subgraph "CLI Layer (Code Entity Space)"
        UserDataCli["UserDataCli"]
        CliCommands["CliCommands"]
    end
    
    subgraph "Data Layer (Code Entity Space)"
        UserDB["UserDB"]
        Storage["Storage"]
    end
    
    DesktopUI --> UserStore
    MobileUI --> UserStore
    
    UserStore -->|HTTP| UsersApi
    UserStore -->|HTTP| DataMgmtApi
    
    CliCommands --> UserDataCli
    
    UsersApi --> UserService
    DataMgmtApi --> UserService
    UserDataCli --> UserService
    
    UserService --> UserDB
    UserService --> Storage
```
Sources: [pkg/api/users.go:21-47](), [pkg/services/users.go:30-57](), [pkg/cli/user_data.go:23-50](), [cmd/user_data.go:18-21]()

## Backend Service Architecture

The `UserService` manages all database interactions and core business logic for users, utilizing Xorm for ORM operations [pkg/services/users.go:30-56](). 

Key operations include `CreateUser` [pkg/services/users.go:185-233]() which handles salted password generation [pkg/services/users.go:207-219](), `GetUserById` [pkg/services/users.go:87-103]() for quick session lookups, and `UpdateUser` [pkg/services/users.go:235-258]() for profile changes.

Sources: [pkg/services/users.go:30-56](), [pkg/services/users.go:87-103](), [pkg/services/users.go:185-233](), [pkg/services/users.go:235-258]()

## High-Level Sub-Topic Overviews

### 4.1 Authentication and Authorization
Authentication handles credential validation across internal login, OAuth2 providers, and multi-factor verification workflows [pkg/api/users.go:50-151](). It issues session tokens and manages redirection when application locks trigger. For details, see [Authentication and Authorization](#4.1).

Sources: [pkg/api/users.go:50-151]()

### 4.2 User Profile Management
Users can customize regional, currency, and datetime display options [pkg/models/user.go:90-128](). Profiles link directly to locale definitions and account display preferences [src/stores/user.ts:44-163](). For details, see [User Profile Management](#4.2).

Sources: [pkg/models/user.go:90-128](), [src/stores/user.ts:44-163]()

### 4.3 User Data Management
Data operations include full entity statistics, CSV/TSV data exports, and complete account resets via data clearing routines [pkg/api/data_managements.go:62-171](). Security confirmations are enforced on destructive actions. For details, see [User Data Management](#4.3).

Sources: [pkg/api/data_managements.go:62-171]()

### 4.4 Avatar Management
The avatar system supports custom image uploads and storage backends with cache-busting identifiers to ensure fresh avatar delivery across desktop and mobile clients [pkg/services/users.go:141-183](). For details, see [Avatar Management](#4.4).

Sources: [pkg/services/users.go:141-183]()

### 4.5 Feature Restrictions and Permissions
Administrators can restrict specific user capabilities via bitwise flags stored in `FeatureRestriction`, controlling access to features globally or per user [pkg/models/user.go:120-120](), [cmd/user_data.go:124-179](). For details, see [Feature Restrictions and Permissions](#4.5).

Sources: [pkg/models/user.go:120-120](), [cmd/user_data.go:124-179]()

### 4.6 Session and Token Management
JWT tokens, refresh flows, API/MCP tokens, and active session lists are managed via `TokenService` [pkg/cli/user_data.go:30-31](). Old sessions can be explicitly revoked upon password changes or manual logout [pkg/cli/user_data.go:160-167](). For details, see [Session and Token Management](#4.6).

Sources: [pkg/cli/user_data.go:30-31](), [pkg/cli/user_data.go:160-167]()

### 4.7 Security Settings
Security features protect against unauthorized local access using PIN codes and hardware credentials for application unlocking and two-factor checks [pkg/api/users.go:154-201](). For details, see [Security Settings](#4.7).

Sources: [pkg/api/users.go:154-201]()

### 4.8 Cloud Settings Sync
Application preferences and UI settings are synchronized across devices through server-side persistence, ensuring a consistent user experience [pkg/models/user.go:90-128](). For details, see [Cloud Settings Sync](#4.8).

Sources: [pkg/models/user.go:90-128]()

## Administrative CLI Management

The `UserDataCli` toolset allows server administrators to manage users directly via command line flags [pkg/cli/user_data.go:22-33](), [cmd/user_data.go:18-21]().

Title: "CLI User Management Flow"
```mermaid
graph TD
    CliCommands["CliCommands"] --> UserDataCli["UserDataCli"]

    subgraph "UserDataCli Methods (Code Entity Space)"
        AddNewUser["AddNewUser"]
        ModifyUserPassword["ModifyUserPassword"]
    end

    UserDataCli --> UserService["UserService"]
    UserDataCli --> TokenService["TokenService"]
```
Sources: [pkg/cli/user_data.go:22-50](), [cmd/user_data.go:18-90]()

---

