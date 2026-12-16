<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 9 User Interface Guide · fetched 2026-11-19 -->

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [version.sbt](version.sbt)
- [www/package.json](www/package.json)
- [www/src/app/components/header/header.component.js](www/src/app/components/header/header.component.js)
- [www/src/app/components/header/header.html](www/src/app/components/header/header.html)
- [www/src/app/components/header/header.scss](www/src/app/components/header/header.scss)
- [www/src/app/core/core.module.js](www/src/app/core/core.module.js)

</details>



## Purpose and Scope

This document provides a comprehensive guide to using the Cortex web interface, an Angular.js-based single-page application that runs on port 9001. It covers the main UI components, navigation structure, and workflows for running analyses, managing workers, and administering organizations.

For information about programmatic API access, see [API Reference](#8). For backend service architecture details, see [Backend Services](#3.2). For frontend application architecture, see [Frontend Application](#3.3).

---

## Overview

The Cortex web interface is built using Angular.js 1.7.8 and provides role-based access to analysis submission, job monitoring, worker management, and administrative functions. The UI adapts based on user roles (`superAdmin`, `orgAdmin`, `analyze`, `read`) to show only relevant features.

### Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Framework | Angular.js | 1.7.8 |
| Router | UI-Router | 1.0.22 |
| UI Components | Angular UI Bootstrap | 2.5.6 |
| Notifications | Angular UI Notification | 0.3.6 |
| Build Tool | Webpack | 3.5.0 |
| CSS Framework | Bootstrap SASS | 3.4.1 |

**Sources:** [www/package.json:18-44]()

---

## UI Architecture

### Component Hierarchy

```mermaid
graph TB
    AppModule["app.module.js<br/>Main Application"]
    CoreModule["core.module.js<br/>Core Services & Directives"]
    
    MainPage["main-page.component.js<br/>Main Layout Container"]
    HeaderComponent["header.component.js<br/>Navigation Bar"]
    
    AnalyzersPage["analyzers-page.component.js<br/>Analyzer Management"]
    RespondersPage["responders-page.component.js<br/>Responder Management"]
    JobsPage["jobs-page.component.js<br/>Jobs History"]
    OrganizationPage["organization-page.component.js<br/>Org Administration"]
    OrganizationsPage["organizations-page.component.js<br/>Orgs List (superAdmin)"]
    UsersPage["users-page.component.js<br/>Users Management (superAdmin)"]
    SettingsPage["settings-page.component.js<br/>User Settings"]
    
    AuthService["AuthService<br/>Authentication & Authorization"]
    AnalyzerService["AnalyzerService<br/>Worker Operations"]
    NotificationService["NotificationService<br/>Alert System"]
    AlertService["AlertService<br/>Organization Alerts"]
    UserService["UserService<br/>User Operations"]
    ModalService["ModalService<br/>Dialog Management"]
    
    AppModule --> CoreModule
    AppModule --> MainPage
    MainPage --> HeaderComponent
    MainPage --> AnalyzersPage
    MainPage --> RespondersPage
    MainPage --> JobsPage
    MainPage --> OrganizationPage
    MainPage --> OrganizationsPage
    MainPage --> UsersPage
    MainPage --> SettingsPage
    
    HeaderComponent --> AuthService
    HeaderComponent --> AnalyzerService
    HeaderComponent --> NotificationService
    HeaderComponent --> AlertService
    
    AnalyzersPage --> AnalyzerService
    RespondersPage --> AnalyzerService
    JobsPage --> AnalyzerService
    OrganizationPage --> UserService
    OrganizationsPage --> UserService
    
    AnalyzerService --> ModalService
    AnalyzerService --> NotificationService
```

**Sources:** [www/src/app/core/core.module.js:1-61](), [www/src/app/components/header/header.component.js:1-107]()

---

## Navigation & Layout

### Header Navigation Bar

The primary navigation is implemented in `HeaderComponent` and provides role-based access to different sections. The navigation bar adapts dynamically based on the current user's roles.

```mermaid
graph LR
    subgraph "Navigation Items"
        NewAnalysis["New Analysis Button<br/>require-roles: orgadmin,analyze"]
        JobsHistory["Jobs History<br/>require-roles: orgadmin,analyze"]
        Analyzers["Analyzers<br/>require-roles: orgadmin,analyze"]
        Responders["Responders<br/>require-roles: orgadmin,analyze"]
        Organization["Organization<br/>require-roles: orgadmin"]
        Organizations["Organizations<br/>require-roles: superadmin"]
        Users["Users<br/>require-roles: superadmin"]
        ProfileDropdown["Profile Dropdown<br/>Settings, About, Logout"]
    end
    
    subgraph "Role Visibility"
        AnalyzeRole["analyze role"]
        OrgAdminRole["orgAdmin role"]
        SuperAdminRole["superAdmin role"]
    end
    
    AnalyzeRole --> NewAnalysis
    AnalyzeRole --> JobsHistory
    AnalyzeRole --> Analyzers
    AnalyzeRole --> Responders
    
    OrgAdminRole --> Organization
    OrgAdminRole --> NewAnalysis
    OrgAdminRole --> JobsHistory
    OrgAdminRole --> Analyzers
    OrgAdminRole --> Responders
    
    SuperAdminRole --> Organizations
    SuperAdminRole --> Users
```

**Sources:** [www/src/app/components/header/header.html:12-119]()

### Navigation Menu Items

The header template defines the following navigation structure:

| Menu Item | Icon | Route | Required Roles | Description |
|-----------|------|-------|----------------|-------------|
| New Analysis | `fa-plus` | N/A (modal) | `orgadmin`, `analyze` | Opens analysis submission modal |
| Jobs History | `fa-hourglass` | `main.jobs` | `orgadmin`, `analyze` | View all submitted jobs |
| Analyzers | `fa-cogs` | `main.analyzers` | `orgadmin`, `analyze` | Manage analyzers |
| Responders | `fa-forward` | `main.responders` | `orgadmin`, `analyze` | Manage responders |
| Organization | `fa-file-text` | `main.organization` | `orgadmin` | Organization settings |
| Organizations | `fa-file-text` | `main.organizations` | `superadmin` | Manage all organizations |
| Users | `fa-users` | `main.users` | `superadmin` | Manage system users |

**Sources:** [www/src/app/components/header/header.html:25-66]()

### Alert System

The navigation bar includes an alert indicator on the Organization menu item that displays a notification badge when there are pending alerts for the current organization.

```html
<i class="fa fa-file-text" ng-if="$ctrl.AlertService.isEmpty()"></i>
<i class="fa fa-file-text notif-badge" ng-if="$ctrl.AlertService.nonEmpty()"></i>
```

The `AlertService` provides:
- `startUpdate()`: Begins polling for alerts [www/src/app/components/header/header.component.js:50]()
- `stopUpdate()`: Stops polling when component is destroyed [www/src/app/components/header/header.component.js:51-53]()
- `isEmpty()`: Returns true if no alerts exist
- `nonEmpty()`: Returns true if alerts are present

The notification badge CSS creates a red dot indicator:

```css
.notif-badge:after {
  position: absolute;
  content: "";
  width: 10px;
  height: 10px;
  left: -5px;
  top: -5px;
  background-color: rgb(240, 43, 43);
  border-radius: 50%;
}
```

**Sources:** [www/src/app/components/header/header.html:50-51](), [www/src/app/components/header/header.component.js:33](), [www/src/app/components/header/header.scss:25-38]()

### Profile Dropdown

The profile dropdown menu is located in the top-right corner and contains:

- **Settings** (`main.settings`): User account settings including password and API key management
- **About**: Opens modal with Cortex version and configuration information [www/src/app/components/header/header.component.js:84-93]()
- **Logout**: Terminates the user session and redirects to login page [www/src/app/components/header/header.component.js:36-44]()

**Sources:** [www/src/app/components/header/header.html:89-115]()

---

## Running Analyses

### New Analysis Workflow

The "New Analysis" button in the header initiates the job submission workflow through the `newAnalysis()` method:

```mermaid
sequenceDiagram
    participant User
    participant HeaderComponent
    participant AnalyzerService
    participant RunModal
    participant NotificationService
    participant StateManager
    
    User->>HeaderComponent: Click "New Analysis"
    HeaderComponent->>AnalyzerService: list()
    AnalyzerService-->>HeaderComponent: Available analyzers
    HeaderComponent->>AnalyzerService: openRunModal(analyzers, {})
    AnalyzerService->>RunModal: Display modal
    User->>RunModal: Select observable type & data
    User->>RunModal: Select analyzers
    User->>RunModal: Submit
    RunModal-->>AnalyzerService: Job submission responses
    AnalyzerService-->>HeaderComponent: Success responses
    HeaderComponent->>StateManager: Navigate to main.jobs
    HeaderComponent->>NotificationService: Show success messages
    NotificationService->>User: Display notifications
```

**Sources:** [www/src/app/components/header/header.component.js:56-82]()

### Analysis Submission Process

The `newAnalysis()` method implements the following logic:

1. **Fetch Available Analyzers**: Calls `AnalyzerService.list()` to retrieve all analyzers enabled for the current organization [www/src/app/components/header/header.component.js:57]()

2. **Open Modal**: Invokes `AnalyzerService.openRunModal(analyzers, {})` which presents a modal dialog for job submission [www/src/app/components/header/header.component.js:58]()

3. **Process Responses**: On successful submission, the promise resolves with an array of job responses [www/src/app/components/header/header.component.js:59]()

4. **Navigation**: If already on the jobs page, reloads the state; otherwise navigates to `main.jobs` [www/src/app/components/header/header.component.js:60-64]()

5. **Notifications**: Displays success notification for each submitted job, showing analyzer name and observable data [www/src/app/components/header/header.component.js:66-71]()

6. **Error Handling**: Catches errors and displays appropriate error messages [www/src/app/components/header/header.component.js:73-81]()

**Sources:** [www/src/app/components/header/header.component.js:56-82]()

### Observable Input Types

Based on the system architecture (see [Observables & Data Types](#4.1)), the analysis modal accepts the following observable types:

- **IP**: IPv4 or IPv6 addresses
- **Domain**: Domain names
- **URL**: Web URLs
- **Hash**: File hashes (MD5, SHA1, SHA256)
- **File**: File upload for malware/document analysis
- **Mail**: Email addresses
- **Filename**: File names without content
- **Registry**: Windows registry keys
- **User-Agent**: HTTP user agent strings
- **Other**: Custom observable types

---

## Jobs & Reports Interface

### Jobs History Page

The Jobs History page (`main.jobs` state) displays all analysis jobs submitted within the organization. Users can:

- View job status (Waiting, InProgress, Success, Failure)
- Filter jobs by analyzer, data type, status, and date range
- Search jobs by observable data
- View detailed reports and extracted artifacts
- Re-run failed or timed-out analyses

### Job Status Indicators

The job lifecycle includes the following states:

| Status | Description | User Actions |
|--------|-------------|--------------|
| Waiting | Job queued for execution | Cancel, View details |
| InProgress | Currently executing | View details |
| Success | Completed successfully | View report, Download artifacts |
| Failure | Execution failed | View error, Re-run |
| Deleted | Job manually deleted | None |

**Sources:** See [Jobs & Execution Lifecycle](#4.3) for complete state machine details.

### Report Viewing

Job reports are structured with three main sections:

1. **Summary**: Short text description of analysis results
2. **Full**: Complete JSON report with all extracted data and IOCs
3. **Operations**: List of operations performed during analysis

**Sources:** See [Reports & Artifacts](#4.4) for report structure details.

### Artifacts Display

Artifacts are observables extracted from analysis results. Each artifact includes:

- **Data Type**: The type of observable (ip, domain, file, etc.)
- **Data Value**: The actual observable value
- **TLP**: Traffic Light Protocol classification level
- **Tags**: Contextual tags applied to the artifact

Artifacts can be submitted for further analysis directly from the report view.

**Sources:** See [Reports & Artifacts](#4.4) for artifact data model.

---

## Analyzer Management UI

### Analyzers Page

The Analyzers page (`main.analyzers` state) provides organization-level management of available analyzers. This page is accessible to users with `orgadmin` or `analyze` roles.

### Analyzer List View

```mermaid
graph TD
    subgraph "Analyzer Catalog"
        CatalogRefresh["Refresh Catalog Button"]
        CatalogURLs["Configured Catalog URLs"]
        LocalPath["Local Worker Definitions"]
    end
    
    subgraph "Analyzer Display"
        EnabledList["Enabled Analyzers List"]
        DisabledList["Available Analyzers List"]
        AnalyzerCard["Analyzer Card<br/>Name, Version, DataTypes, Rate"]
    end
    
    subgraph "Analyzer Actions"
        EnableButton["Enable Button"]
        ConfigureButton["Configure Button"]
        DisableButton["Disable Button"]
    end
    
    subgraph "Configuration Panel"
        BaseConfig["Base Configuration<br/>From Definition"]
        GlobalConfig["Global Configuration<br/>System-wide"]
        LocalConfig["Organization Configuration<br/>Org-specific"]
        RateLimit["Rate Limiting<br/>rate + rateUnit"]
        CacheDuration["Cache Duration<br/>jobCache"]
    end
    
    CatalogRefresh --> CatalogURLs
    CatalogRefresh --> LocalPath
    CatalogURLs --> EnabledList
    CatalogURLs --> DisabledList
    LocalPath --> EnabledList
    LocalPath --> DisabledList
    
    EnabledList --> AnalyzerCard
    DisabledList --> AnalyzerCard
    
    AnalyzerCard --> EnableButton
    AnalyzerCard --> ConfigureButton
    AnalyzerCard --> DisableButton
    
    ConfigureButton --> ConfigurationPanel
    ConfigurationPanel --> BaseConfig
    ConfigurationPanel --> GlobalConfig
    ConfigurationPanel --> LocalConfig
    ConfigurationPanel --> RateLimit
    ConfigurationPanel --> CacheDuration
```

**Sources:** See [Worker Management](#6) for detailed worker management concepts.

### Analyzer Configuration Interface

Each analyzer can be configured at three levels (see [Enabling & Configuring Workers](#6.2)):

1. **Base Configuration**: Defined in the analyzer's JSON definition (read-only in UI)
2. **Global Configuration**: System-wide defaults set by administrators
3. **Organization Configuration**: Organization-specific overrides (editable by orgAdmin)

The configuration UI displays:

- **Configuration Items**: Key-value pairs for API keys, endpoints, and parameters
- **Data Type Support**: List of observable types the analyzer can process
- **Rate Limiting**: Maximum job rate and time unit (Second/Minute/Hour)
- **Cache Settings**: Duration for which similar job results are cached
- **Docker Image**: Container image used for Docker/Kubernetes execution (if applicable)
- **Command**: Process command line (if applicable)

### Rate Limiting Display

The Analyzers admin page includes a cache column showing the configured cache duration for each analyzer, as mentioned in the changelog:

> Display cache configuration in analyzer admin page

This allows administrators to quickly see which analyzers cache results and for how long.

**Sources:** [CHANGELOG.md:233]()

---

## Responder Management UI

### Responders Page

The Responders page (`main.responders` state) provides similar functionality to the Analyzers page but for responder workers. Responders are automated response actions that can be triggered on observables or cases.

### Key Differences from Analyzers

| Aspect | Analyzers | Responders |
|--------|-----------|------------|
| Purpose | Analyze observables to extract intelligence | Perform automated response actions |
| Input | Single observable | Observable or case context |
| Output | Report with artifacts | Operation result |
| Execution Trigger | Manual or TheHive integration | Manual or automated workflow |
| Cache Behavior | Results cached per configuration | Typically not cached |

**Sources:** See [Workers: Analyzers & Responders](#4.2) for conceptual differences.

---

## Organization Administration

### Organization Page

The Organization page (`main.organization` state) is accessible to users with the `orgadmin` role and provides management capabilities for:

- **Users**: Create, update, and delete organization users
- **Workers**: Enable/disable and configure analyzers and responders
- **Settings**: Organization-level configuration and preferences

### Organization Alert System

The Organization page includes an alert notification system that indicates when configuration issues or updates require attention. The alert badge appears on the "Organization" menu item in the header.

**Sources:** [www/src/app/components/header/header.html:50-51](), [CHANGELOG.md:37]()

### User Management Interface

Organization administrators can:

1. **Create Users**: Add new users to the organization with specific roles
2. **Assign Roles**: Grant `orgadmin`, `analyze`, or `read` roles
3. **Manage API Keys**: Generate and view API keys for programmatic access
4. **Update User Status**: Enable or disable user accounts
5. **Reset Passwords**: Trigger password reset for local authentication users

**Sources:** See [User Management](#7.3) for API-level user management operations.

### Worker Configuration at Organization Level

Organization administrators can configure worker settings including:

- **API Keys**: Organization-specific API keys for external services
- **Endpoints**: Custom endpoint URLs for analyzers
- **Parameters**: Analyzer-specific configuration values
- **Rate Limits**: Override default rate limiting settings
- **Cache Duration**: Customize cache period for specific analyzers

**Sources:** See [Enabling & Configuring Workers](#6.2) for configuration hierarchy.

---

## Organizations Management (superAdmin)

### Organizations List Page

The Organizations page (`main.organizations` state) is accessible only to users with the `superadmin` role and provides system-wide organization management.

### Organization CRUD Operations

Super administrators can:

1. **Create Organizations**: Add new organizations to the system
2. **View Organization Details**: Access organization configuration and users
3. **Update Organization Settings**: Modify name, description, and status
4. **Delete Organizations**: Remove organizations and all associated data
5. **Manage Organization Users**: Assign users to organizations and set roles

**Sources:** See [Organization Management API](#8.4) for programmatic operations.

---

## Users Management (superAdmin)

### Users List Page

The Users page (`main.users` state) is accessible only to users with the `superadmin` role and provides system-wide user management across all organizations.

### Cross-Organization User Management

Super administrators have the following capabilities:

1. **Create Users**: Add users to any organization with any role
2. **View All Users**: List users across all organizations with filtering
3. **Update User Roles**: Modify roles including granting `superAdmin` status
4. **Transfer Users**: Move users between organizations
5. **Manage API Keys**: View and regenerate API keys for any user
6. **Delete Users**: Remove users from the system

**Note**: The special "cortex" organization is reserved for `superAdmin` users only and cannot contain regular users. See [Authorization & Access Control](#7.4) for details.

**Sources:** See [User Management](#7.3) and [Users, Roles & Permissions](#4.6) for access control details.

---

## User Settings Page

### Settings Interface

The Settings page (`main.settings` state) is accessible to all authenticated users and provides:

1. **Profile Information**: View and update name and login
2. **Password Management**: Change password (for local authentication users)
3. **API Key Management**: View and regenerate personal API key
4. **Session Information**: Current organization and role assignments

### API Key Display

As mentioned in the changelog, users with `read` or `analyze` roles can display and change their own API keys:

> Let a Read/Analyze User Display/Change their API Key

This feature allows non-admin users to access their API credentials for programmatic integration without requiring administrator intervention.

**Sources:** [CHANGELOG.md:265]()

---

## Core Services and Directives

### Authentication Services

The UI relies on `AuthService` for authentication and authorization checks:

- **isOrgAdmin(user)**: Checks if user has `orgadmin` role [www/src/app/components/header/header.component.js:47]()
- **isSuperAdmin(user)**: Checks if user has `superadmin` role [www/src/app/components/header/header.component.js:48]()
- **logout()**: Terminates session and returns to login page [www/src/app/components/header/header.component.js:36-44]()

### Notification Service

The `NotificationService` provides toast-style notifications for:

- **Success Messages**: Green notifications for successful operations [www/src/app/components/header/header.component.js:67-71]()
- **Error Messages**: Red notifications for failures [www/src/app/components/header/header.component.js:75-79]()
- **Warning Messages**: Yellow notifications for warnings
- **Info Messages**: Blue notifications for informational messages

**Sources:** [www/src/app/components/header/header.component.js:20](), [www/src/app/core/core.module.js:16]()

### Role-Based Directive

The `require-roles` directive controls element visibility based on user roles:

```html
<ul class="ml-l nav navbar-nav" require-roles="orgadmin,analyze">
```

This directive checks if the current user has any of the specified roles (comma-separated) and shows/hides the element accordingly.

**Sources:** [www/src/app/components/header/header.html:25](), [www/src/app/core/core.module.js:7]()

### Modal Service

The `ModalService` manages dialog boxes throughout the application:

- **Run Analysis Modal**: Analyzer/responder selection and job submission
- **Configuration Modals**: Worker configuration editing
- **Confirmation Dialogs**: User action confirmations
- **About Modal**: Application version and information [www/src/app/components/header/header.component.js:84-93]()

**Sources:** [www/src/app/core/core.module.js:29]()

---

## UI State Management

### UI-Router States

The application uses UI-Router for state management with the following primary states:

| State | URL | Component | Access Level |
|-------|-----|-----------|--------------|
| `login` | `/login` | Login page | Public |
| `main` | `/` | Main layout | Authenticated |
| `main.jobs` | `/jobs` | Jobs history | analyze, orgadmin, superadmin |
| `main.analyzers` | `/analyzers` | Analyzers list | analyze, orgadmin, superadmin |
| `main.responders` | `/responders` | Responders list | analyze, orgadmin, superadmin |
| `main.organization` | `/organization/:id` | Organization page | orgadmin, superadmin |
| `main.organizations` | `/organizations` | Organizations list | superadmin |
| `main.users` | `/users` | Users list | superadmin |
| `main.settings` | `/settings` | User settings | All authenticated |

### State Transitions

The `$state` service manages navigation:

- **State Change**: `$state.go('main.jobs')` [www/src/app/components/header/header.component.js:63]()
- **State Reload**: `$state.reload()` [www/src/app/components/header/header.component.js:61]()
- **State Check**: `$state.is('main.jobs')` [www/src/app/components/header/header.component.js:60]()

**Sources:** [www/src/app/components/header/header.component.js:25]()

---

## Responsive Design

The UI is built with Bootstrap SASS 3.4.1 and includes responsive navigation:

```html
<button type="button" class="navbar-toggle collapsed" data-toggle="collapse" data-target="#navbar-collapse">
  <i class="fa fa-bars"></i>
</button>
```

The navigation collapses into a hamburger menu on smaller screens, with all menu items accessible through the collapsed navigation.

**Sources:** [www/src/app/components/header/header.html:19-21](), [www/package.json:36]()

---

## Build and Development

### Development Server

The frontend includes a webpack-dev-server for local development:

```bash
npm run dev
```

This starts a development server with hot reloading on `http://localhost:8080` by default. The proxy configuration in webpack routes API calls to the backend server.

### Production Build

To build the frontend for production:

```bash
npm run build
```

This generates optimized, minified assets in the `dist/` directory that are packaged into the backend deployment artifacts.

**Sources:** [www/package.json:14-16](), See [Frontend Build](#10.2) for detailed build process.

---

## Common UI Patterns

### Loading States

The UI uses loading indicators during asynchronous operations:

- **Page Loader**: Full-page loading overlay during navigation
- **Inline Spinners**: Button spinners during action processing
- **Progress Indicators**: For long-running operations

### Error Handling

Error states are displayed through:

1. **Toast Notifications**: For transient errors using `NotificationService`
2. **Inline Error Messages**: For form validation errors
3. **Error Pages**: For critical failures (404, 500, etc.)
4. **Modal Dialogs**: For confirmation-required errors

### Form Validation

Forms include:

- **Required Field Validation**: Red border and error message for missing required fields
- **Format Validation**: Pattern matching for emails, URLs, IP addresses
- **Custom Validation**: Directive-based validation (e.g., `compare-to` for password confirmation)
- **Async Validation**: Server-side validation for unique constraints

**Sources:** [www/src/app/core/core.module.js:8]()

---

