<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 6 Administration · fetched 2026-11-17 -->

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/console/admin/organizations/index.js](console/app/controllers/console/admin/organizations/index.js)
- [console/app/controllers/console/admin/organizations/index/users.js](console/app/controllers/console/admin/organizations/index/users.js)
- [console/app/controllers/console/admin/schedule-monitor/logs.js](console/app/controllers/console/admin/schedule-monitor/logs.js)
- [console/app/controllers/console/admin/virtual.js](console/app/controllers/console/admin/virtual.js)
- [console/app/models/company.js](console/app/models/company.js)
- [console/app/routes/console/admin/organizations/index.js](console/app/routes/console/admin/organizations/index.js)
- [console/app/routes/console/admin/schedule-monitor.js](console/app/routes/console/admin/schedule-monitor.js)
- [console/app/routes/console/admin/schedule-monitor/logs.js](console/app/routes/console/admin/schedule-monitor/logs.js)
- [console/app/serializers/company.js](console/app/serializers/company.js)
- [console/app/templates/console/admin.hbs](console/app/templates/console/admin.hbs)
- [console/app/templates/console/admin/organizations/index.hbs](console/app/templates/console/admin/organizations/index.hbs)
- [console/app/templates/console/admin/organizations/index/users.hbs](console/app/templates/console/admin/organizations/index/users.hbs)
- [console/app/templates/console/admin/schedule-monitor.hbs](console/app/templates/console/admin/schedule-monitor.hbs)
- [console/app/templates/console/admin/schedule-monitor/logs.hbs](console/app/templates/console/admin/schedule-monitor/logs.hbs)
- [console/app/templates/console/admin/virtual.hbs](console/app/templates/console/admin/virtual.hbs)

</details>



This document covers the administrative features and interfaces for managing Fleetbase system-wide operations. Administration capabilities include organization management, user oversight, system configuration, and branding customization. These features are accessible via the `console.admin` route namespace and require administrative privileges.

The administration system is implemented primarily in the console application through:
- Admin routes under `console/app/routes/console/admin/` [console/app/routes/console/admin/organizations/index.js:1-20]()
- Admin controllers in `console/app/controllers/console/admin/` [console/app/controllers/console/admin/organizations/index.js:1-155]()
- Admin templates in `console/app/templates/console/admin/` [console/app/templates/console/admin.hbs:1-41]()
- Backend API endpoints with `view: admin` query parameters [console/app/routes/console/admin/organizations/index.js:17-17]()

Sources: [console/app/templates/console/admin.hbs:1-41](), [console/app/controllers/console/admin/organizations/index.js:1-155](), [console/app/routes/console/admin/organizations/index.js:1-20]()

## Administration Architecture

### Route Structure

The admin interface is organized under the `console.admin` route namespace. The sidebar navigation is injected into the main layout using `EmberWormhole` [console/app/templates/console/admin.hbs:3-3]().

| Route | Controller | Purpose |
|-------|-----------|---------|
| `console.admin.index` | - | Admin dashboard overview |
| `console.admin.organizations` | `ConsoleAdminOrganizationsController` | Organization listing and management |
| `console.admin.organizations.index.users` | `ConsoleAdminOrganizationsIndexUsersController` | Organization user management overlay |
| `console.admin.branding` | - | System branding configuration |
| `console.admin.two-fa-settings` | - | Two-factor authentication settings |
| `console.admin.schedule-monitor` | - | Scheduled task monitoring |
| `console.admin.config.services` | - | External services configuration |
| `console.admin.config.mail` | - | Mail system configuration |
| `console.admin.config.filesystem` | - | File storage configuration |
| `console.admin.config.queue` | - | Queue system configuration |
| `console.admin.config.socket` | - | WebSocket configuration |
| `console.admin.config.notification-channels` | - | Push notification configuration |

**Admin Menu Structure Diagram**

```mermaid
graph TB
    AdminRoot["console.admin"]
    
    AdminIndex["console.admin.index"]
    AdminOrgs["console.admin.organizations"]
    AdminOrgUsers["console.admin.organizations.index.users"]
    AdminBrand["console.admin.branding"]
    Admin2FA["console.admin.two-fa-settings"]
    AdminSchedule["console.admin.schedule-monitor"]
    
    ConfigPanel["System Config Panel"]
    ConfigServices["console.admin.config.services"]
    ConfigMail["console.admin.config.mail"]
    ConfigFS["console.admin.config.filesystem"]
    ConfigQueue["console.admin.config.queue"]
    ConfigSocket["console.admin.config.socket"]
    ConfigNotif["console.admin.config.notification-channels"]
    
    VirtualItems["universe.adminMenuItems<br/>(Extension Items)"]
    VirtualPanels["universe.adminMenuPanels<br/>(Extension Panels)"]
    
    AdminRoot --> AdminIndex
    AdminRoot --> AdminOrgs
    AdminOrgs --> AdminOrgUsers
    AdminRoot --> AdminBrand
    AdminRoot --> Admin2FA
    AdminRoot --> AdminSchedule
    AdminRoot --> VirtualItems
    AdminRoot --> VirtualPanels
    
    AdminRoot --> ConfigPanel
    ConfigPanel --> ConfigServices
    ConfigPanel --> ConfigMail
    ConfigPanel --> ConfigFS
    ConfigPanel --> ConfigQueue
    ConfigPanel --> ConfigSocket
    ConfigPanel --> ConfigNotif
```

Sources: [console/app/templates/console/admin.hbs:1-41](), [console/app/controllers/console/admin/organizations/index.js:143-143]()

### Data Flow Architecture

The following diagram illustrates how the Admin console interacts with the backend to manage system resources like Organizations (Companies).

```mermaid
sequenceDiagram
    participant Browser
    participant AdminRoute["ConsoleAdminOrganizationsRoute"]
    participant Controller["ConsoleAdminOrganizationsController"]
    participant Store["Ember Data Store"]
    participant API["Laravel API /companies"]
    
    Browser->>AdminRoute: Navigate to console.admin.organizations
    AdminRoute->>Store: query('company', {view: 'admin', ...params})
    Store->>API: GET /companies?view=admin&page=1&limit=20
    API-->>Store: JSON:API response (Company Models)
    Store-->>Controller: company records
    Controller-->>Browser: Render <Table @rows={{@model}}>
    
    Note over Controller: Controller tracks query params:<br/>name, page, limit, sort
    
    Browser->>Controller: goToCompany(company)
    Controller->>AdminRoute: transitionTo('console.admin.organizations.index.users', public_id)
```

Sources: [console/app/controllers/console/admin/organizations/index.js:1-155](), [console/app/routes/console/admin/organizations/index.js:1-20](), [console/app/templates/console/admin/organizations/index.hbs:8-19]()

## Organization Management

Organization management is handled via the `ConsoleAdminOrganizationsController`. This allows administrators to view, filter, and export company data across the entire system.

- **Organization/Company Administration**: For details on creating and managing organizations, see [Organization Management](#6.1).
- **Ownership Transfer**: The `Company` model provides a `transferOwnership` method [console/app/models/company.js:78-83]() which calls the `companies/transfer-ownership` API endpoint.

**Key Model Attributes**
The `Company` model tracks essential metadata including `onboarding_completed` [console/app/models/company.js:36-36](), `users_count` [console/app/models/company.js:28-28](), and geographic/financial settings like `currency`, `timezone`, and `country` [console/app/models/company.js:30-32]().

Sources: [console/app/controllers/console/admin/organizations/index.js:12-155](), [console/app/models/company.js:7-105]()

## User Management

User administration within the admin console allows for high-level oversight of all users belonging to various organizations.

- **Impersonation**: Administrators can impersonate users via the `impersonateUser` action [console/app/controllers/console/admin/organizations/index/users.js:127-143](), which authenticates the admin as the target user using a token from `auth/impersonate`.
- **Password Management**: Admins can trigger password resets for any user via the `changeUserPassword` action [console/app/controllers/console/admin/organizations/index/users.js:150-155]().
- **Organization Users**: For details on managing users within a specific organization, see [User Management](#6.2).

Sources: [console/app/controllers/console/admin/organizations/index/users.js:127-155]()

## Console Layout and Navigation

The administrative interface uses a modular layout system with a dedicated sidebar for system-level tools.

- **Sidebar Customization**: The admin sidebar supports dynamic items and panels registered through the `menuService` [console/app/templates/console/admin.hbs:10-28]().
- **Virtual Views**: Fleetbase supports "virtual" routes that can render components from lazy-loaded engines [console/app/templates/console/admin/virtual.hbs:7-7]().
- **Navigation Details**: For more on the layout structure and routing, see [Console Layout and Navigation](#6.3).

Sources: [console/app/templates/console/admin.hbs:10-36](), [console/app/templates/console/admin/virtual.hbs:1-11]()

## System Configuration and Monitoring

Fleetbase provides a centralized UI for managing environment-level configurations and monitoring system health.

- **Service Configuration**: Manage settings for mail, filesystems, queues, and sockets directly from the console [console/app/templates/console/admin.hbs:30-35]().
- **Schedule Monitor**: Provides a real-time view of scheduled tasks, their last run status, and execution logs [console/app/templates/console/admin/schedule-monitor.hbs:18-29]().
- **Execution Logs**: Detailed logs for scheduled tasks include memory usage, runtime, and console output [console/app/templates/console/admin/schedule-monitor/logs.hbs:20-30]().
- **Configuration Details**: For technical details on configuring the backend services, see [System Configuration](#6.4).

Sources: [console/app/templates/console/admin.hbs:29-36](), [console/app/templates/console/admin/schedule-monitor.hbs:1-34](), [console/app/templates/console/admin/schedule-monitor/logs.hbs:1-36]()

---

