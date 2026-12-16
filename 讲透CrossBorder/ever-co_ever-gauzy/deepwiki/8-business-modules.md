<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 8 Business Modules · fetched 2026-11-17 -->

# Business Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gauzy/src/app/pages/invoices/invoices-routing.module.ts](apps/gauzy/src/app/pages/invoices/invoices-routing.module.ts)
- [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.component.html](apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.component.html)
- [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.component.ts](apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.component.ts)
- [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.module.ts](apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.module.ts)
- [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.html](apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.html)
- [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.scss](apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.scss)
- [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.ts](apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.ts)
- [apps/gauzy/src/app/pages/organizations/organizations-routing.module.ts](apps/gauzy/src/app/pages/organizations/organizations-routing.module.ts)
- [apps/gauzy/src/app/pages/organizations/organizations.component.html](apps/gauzy/src/app/pages/organizations/organizations.component.html)
- [apps/gauzy/src/app/pages/organizations/organizations.component.scss](apps/gauzy/src/app/pages/organizations/organizations.component.scss)
- [apps/gauzy/src/app/pages/organizations/organizations.component.ts](apps/gauzy/src/app/pages/organizations/organizations.component.ts)
- [apps/gauzy/src/app/pages/organizations/organizations.module.ts](apps/gauzy/src/app/pages/organizations/organizations.module.ts)
- [apps/gauzy/src/app/pages/pages-routing.module.ts](apps/gauzy/src/app/pages/pages-routing.module.ts)
- [apps/gauzy/src/app/pages/pages.component.ts](apps/gauzy/src/app/pages/pages.component.ts)
- [packages/plugins/job-proposal-ui/src/lib/proposal/components/proposal-details/proposal-details.component.scss](packages/plugins/job-proposal-ui/src/lib/proposal/components/proposal-details/proposal-details.component.scss)

</details>



This page documents the core business functionality modules including organization management, employee management, financial operations (invoices, expenses, income), task and project management, candidate recruitment (ATS), and time off management. Each module is implemented as a lazy-loaded Angular feature module under `/pages/*`, protected by `PermissionsGuard`, and integrated with the shared `Store` service for multi-tenant context.

| Child Page | Module | Primary Route |
|-----------|--------|---------------|
| [8.1 Organization Management](#8.1) | Organizations | `/pages/organizations` |
| [8.2 Employee Management](#8.2) | Employees | `/pages/employees` |
| [8.3 Invoice and Estimate Management](#8.3) | Invoices | `/pages/accounting/invoices` |
| [8.4 Task and Project Management](#8.4) | Tasks / Projects | `/pages/tasks`, `/pages/projects` |
| [8.5 Financial Operations](#8.5) | Income / Expenses | `/pages/accounting/income`, `/pages/accounting/expenses` |
| [8.6 Candidate Management (ATS)](#8.6) | Candidates | `/pages/employees/candidates` |
| [8.7 Time Off Management](#8.7) | Time Off | `/pages/time-off` |

For time tracking functionality, see [Time Tracking System](#7). For configuration and feature toggles, see [Configuration and Environment Management](#9). For the overall application shell, see [Application Shell and Pages Component](#5.1).

---

## Business Module Structure

Business functionality is organized into lazy-loaded Angular modules registered under the `PagesRoutingModule`. Routes are generated dynamically via `PageRouteRegistryService` and protected by `PermissionsGuard`.

**Business Module Architecture: Route to Component Mapping**

```mermaid
graph TB
    subgraph PagesShell["PagesComponent Shell"]
        PagesComponent["PagesComponent\napp/pages/pages.component.ts\nRoute: /pages"]
        PagesRoutingModule["PagesRoutingModule\napp/pages/pages-routing.module.ts\nUses: PageRouteRegistryService"]
    end

    subgraph OrganizationsModule["OrganizationsModule"]
        OrganizationsComponent["OrganizationsComponent\nRoute: /pages/organizations\nService: OrganizationsService"]
        EditOrganizationComponent["EditOrganizationComponent\nRoute: /pages/organizations/edit/:id"]
        EditOrganizationSettingsComponent["EditOrganizationSettingsComponent\nTabs: main/location/settings"]
        EditOrganizationMainComponent["EditOrganizationMainComponent"]
        EditOrganizationLocationComponent["EditOrganizationLocationComponent"]
        EditOrganizationOtherSettingsComponent["EditOrganizationOtherSettingsComponent"]
    end

    subgraph InvoicesModule["InvoicesModule"]
        InvoicesComponent["InvoicesComponent\nRoute: /pages/accounting/invoices\nService: InvoicesService"]
        InvoiceAddComponent["InvoiceAddComponent\nRoute: /pages/accounting/invoices/add"]
        InvoiceEditComponent["InvoiceEditComponent\nRoute: /pages/accounting/invoices/edit/:id"]
        EstimatesComponent["EstimatesComponent\nRoute: /pages/accounting/invoices/estimates"]
        EstimateAddComponent["EstimateAddComponent"]
        EstimateEditComponent["EstimateEditComponent"]
        InvoicePaymentsComponent["InvoicePaymentsComponent\nRoute: /pages/accounting/invoices/payments/:id"]
    end

    subgraph EmployeesModule["EmployeesModule"]
        EmployeesComponent["EmployeesComponent\nRoute: /pages/employees\nService: EmployeesService"]
        EditEmployeeComponent["EditEmployeeComponent\nRoute: /pages/employees/edit/:id"]
    end

    subgraph TasksModule["TasksModule"]
        TasksComponent["TasksComponent\nRoute: /pages/tasks\nService: TasksService"]
        MyTasksComponent["MyTasksComponent\nRoute: /pages/tasks/me\nDynamic menu item"]
    end

    subgraph CandidatesModule["CandidatesModule"]
        CandidatesComponent["CandidatesComponent\nRoute: /pages/employees/candidates\nService: CandidateService"]
        EditCandidateComponent["EditCandidateComponent"]
    end

    PagesComponent --> PagesRoutingModule
    PagesRoutingModule --> OrganizationsComponent
    PagesRoutingModule --> InvoicesComponent
    PagesRoutingModule --> EmployeesComponent
    PagesRoutingModule --> TasksComponent
    PagesRoutingModule --> CandidatesComponent

    OrganizationsComponent --> EditOrganizationComponent
    EditOrganizationComponent --> EditOrganizationSettingsComponent
    EditOrganizationSettingsComponent --> EditOrganizationMainComponent
    EditOrganizationSettingsComponent --> EditOrganizationLocationComponent
    EditOrganizationSettingsComponent --> EditOrganizationOtherSettingsComponent

    InvoicesComponent --> InvoiceAddComponent
    InvoicesComponent --> InvoiceEditComponent
    InvoicesComponent --> EstimatesComponent
    InvoicesComponent --> InvoicePaymentsComponent
    EstimatesComponent --> EstimateAddComponent
    EstimatesComponent --> EstimateEditComponent

    EmployeesComponent --> EditEmployeeComponent
    TasksComponent --> MyTasksComponent
    CandidatesComponent --> EditCandidateComponent
```

Sources: [apps/gauzy/src/app/pages/pages-routing.module.ts:1-19](), [apps/gauzy/src/app/pages/organizations/organizations-routing.module.ts:1-40](), [apps/gauzy/src/app/pages/invoices/invoices-routing.module.ts:1-194]()

---

## Pages Component Shell

The `PagesComponent` [apps/gauzy/src/app/pages/pages.component.ts:37-359]() serves as the authenticated application shell for all business modules. It handles user initialization, permission loading, organization context management, and dynamic navigation menu construction via `NavMenuBuilderService`.

### Key Responsibilities

| Responsibility | Method / Service |
|---|---|
| User initialization | `_createEntryPoint()` → `UsersService.getMe()` |
| Tenant onboarding redirect | Checks `user.tenantId`; redirects to `/onboarding/tenant` if null |
| Permission loading | `PermissionsService.loadPermissions()` → `NgxPermissionsService.loadPermissions()` |
| Organization context | Subscribes to `Store.selectedOrganization$` |
| Report menu items | `ReportService.menuItems$` → `NavMenuBuilderService.addNavMenuItem()` |
| AI integration settings | `IntegrationsService.getIntegrationByOptions()` with `IntegrationEnum.GAUZY_AI` |
| Employee task menu | `addTasksNavigationMenuItems()` (conditional on `user.employee?.id`) |
| Org manage menu | `addOrganizationManageMenuItem()` with `PermissionsEnum.ALL_ORG_EDIT` |

**PagesComponent Initialization and Menu Construction**

```mermaid
sequenceDiagram
    participant ActivatedRoute
    participant PagesComponent
    participant Store
    participant UsersService
    participant PermissionsService
    participant NgxPermissionsService
    participant NavMenuBuilderService
    participant ReportService
    participant IntegrationsService

    ActivatedRoute->>PagesComponent: "route.data emits IUser"
    PagesComponent->>PagesComponent: "Check user.tenantId"
    alt No tenantId
        PagesComponent->>PagesComponent: "router.navigate(['/onboarding/tenant'])"
    end
    PagesComponent->>PagesComponent: "_createEntryPoint()"
    PagesComponent->>UsersService: "getMe(['role','tenant','tenant.featureOrganizations'])"
    UsersService-->>PagesComponent: "IUser"
    PagesComponent->>Store: "store.user = user"
    PagesComponent->>PermissionsService: "loadPermissions()"
    PermissionsService-->>PagesComponent: "IRolePermission[]"
    PagesComponent->>NgxPermissionsService: "loadPermissions(permissions)"
    
    Store->>PagesComponent: "selectedOrganization$ emits IOrganization"
    PagesComponent->>ReportService: "getReportMenuItems({tenantId, organizationId})"
    ReportService-->>PagesComponent: "menuItems$ emits NavMenuSectionItem[]"
    PagesComponent->>PagesComponent: "removeOrganizationReportsMenuItems(previousOrg)"
    PagesComponent->>NavMenuBuilderService: "addNavMenuItem(reportItem, 'reports')"
    
    PagesComponent->>IntegrationsService: "getIntegrationByOptions({name: GAUZY_AI})"
    IntegrationsService-->>PagesComponent: "IIntegration"
    
    PagesComponent->>NavMenuBuilderService: "addOrganizationManageMenuItem(org)"
    PagesComponent->>NavMenuBuilderService: "addTasksNavigationMenuItems()"
```

Sources: [apps/gauzy/src/app/pages/pages.component.ts:59-130](), [apps/gauzy/src/app/pages/pages.component.ts:324-353](), [apps/gauzy/src/app/pages/pages.component.ts:286-305]()

### Dynamic Navigation Menu System

The `PagesComponent` dynamically constructs navigation menus based on organization context and user permissions. Menu items are managed through the `NavMenuBuilderService`, which adds/removes items by unique IDs.

**Organization-Scoped Report Menus**

Report menu items are scoped per organization using composite IDs: `${itemId}-${organizationId}-${tenantId}`. When the selected organization changes, `PagesComponent` removes old menu items via `removeOrganizationReportsMenuItems()` [apps/gauzy/src/app/pages/pages.component.ts:163-179]() and adds new ones via `addOrRemoveOrganizationReportsMenuItems()` [apps/gauzy/src/app/pages/pages.component.ts:184-211]().

The base report item IDs returned by `getReportMenuBaseItemIds()` [apps/gauzy/src/app/pages/pages.component.ts:218-232]() are:

| Report ID | Description |
|-----------|-------------|
| `amounts-owed` | Outstanding amounts report |
| `apps-urls` | Applications and URLs tracking |
| `client-budgets` | Client budget reports |
| `daily-limits` | Daily spending limits |
| `expense` | Expense reports |
| `manual-time-edits` | Manual time log edits |
| `payments` | Payment transactions |
| `project-budgets` | Project budget reports |
| `time-activity` | Time-based activity reports |
| `weekly` | Weekly summaries |
| `weekly-limits` | Weekly spending limits |

**Conditional Menu Items**

The "My Tasks" menu item is dynamically added only when the logged-in user has an associated employee profile (`user.employee?.id` exists). This item is inserted into the `tasks` section before the `tasks-team` item using `addTasksNavigationMenuItems()` [apps/gauzy/src/app/pages/pages.component.ts:260-279]().

The "Manage" organization menu item is added via `addOrganizationManageMenuItem()` [apps/gauzy/src/app/pages/pages.component.ts:238-255]() and links to `/pages/organizations/edit/${organization.id}` with permission key `PermissionsEnum.ALL_ORG_EDIT`.

Sources: [apps/gauzy/src/app/pages/pages.component.ts:163-279]()

Details for each module are covered in the child pages listed above. The remainder of this page describes the patterns common to all business modules.

---

## Common Module Patterns

All business modules follow consistent architectural patterns:

### Routing and Permission Guards

**Route Protection Pattern**

```mermaid
graph TB
    subgraph RouteDefinition["Route Definition"]
        path["path: '/pages/organizations'"]
        component["component: OrganizationsComponent"]
        canActivate["canActivate: [PermissionsGuard]"]
    end
    
    subgraph RouteData["Route Data Configuration"]
        permissions["data.permissions.only:\n[PermissionsEnum.ALL_ORG_VIEW]"]
        redirectTo["data.permissions.redirectTo:\nredirectTo() => '/pages/dashboard'"]
        selectors["data.selectors:\n{organization: false, date: false,\nemployee: false, project: false, team: false}"]
    end
    
    subgraph RouteResolvers["Route Resolvers"]
        DateRangePickerResolver["resolve.dates:\nDateRangePickerResolver"]
    end
    
    subgraph GuardExecution["PermissionsGuard Execution"]
        checkPerms["Check user has ALL_ORG_VIEW permission"]
        allow["Allow navigation"]
        deny["Redirect to /pages/dashboard"]
    end
    
    canActivate --> checkPerms
    permissions --> checkPerms
    checkPerms -->|Has permission| allow
    checkPerms -->|No permission| deny
    deny --> redirectTo
    
    path --> component
    component --> RouteData
    component --> RouteResolvers
```

**Sources:** [apps/gauzy/src/app/pages/invoices/invoices-routing.module.ts:18-36](), [apps/gauzy/src/app/pages/organizations/organizations-routing.module.ts:11-28]()

### Service Layer Pattern

All business modules use dedicated services for data operations:

| Service Type | Responsibilities | Example |
|-------------|------------------|---------|
| CRUD Service | Create, Read, Update, Delete | `OrganizationsService`, `InvoicesService` |
| Store Service | State management, caching | `OrganizationEditStore`, `Store` |
| Integration Service | External system integration | `IntegrationsService`, `IntegrationEntitySettingServiceStoreService` |

### Component Communication

Components communicate through:

1. **Store Observables**: `Store.selectedOrganization$`, `Store.user$`, `Store.userRolePermissions$`
2. **Event Emitters**: Parent-child component communication
3. **Router State**: Passing data via route data and query params
4. **Dialog Services**: `NbDialogService` for modals and mutations

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:44-48](), [apps/gauzy/src/app/pages/pages.component.ts:77-111]()

### Smart Table Configuration Pattern

List components across business modules use `angular2-smart-table` with `LocalDataSource` for client-side data management and custom render components for cell presentation.

**OrganizationsComponent Smart Table Example**

The `OrganizationsComponent` [apps/gauzy/src/app/pages/organizations/organizations.component.ts:38-335]() configures its smart table in `_loadSmartTableSettings()` [apps/gauzy/src/app/pages/organizations/organizations.component.ts:135-185]():

```typescript
settingsSmartTable = {
    actions: false,
    selectedRowIndex: -1,
    pager: {
        display: false,
        perPage: pagination ? pagination.itemsPerPage : this.minItemPerPage
    },
    columns: {
        name: {
            title: this.getTranslation('SM_TABLE.CLIENT_NAME'),
            type: 'custom',
            renderComponent: OrganizationWithTagsComponent,
            componentInitFunction: (instance: OrganizationWithTagsComponent, cell: Cell) => {
                instance.rowData = cell.getRow().getData();
                instance.value = cell.getRawValue();
            }
        },
        totalEmployees: {
            title: this.getTranslation('SM_TABLE.EMPLOYEES'),
            type: 'custom',
            width: '200px',
            isFilterable: false,
            renderComponent: OrganizationTotalEmployeesCountComponent
        },
        currency: {
            type: 'custom',
            width: '200px',
            renderComponent: OrganizationsCurrencyComponent
        },
        status: {
            type: 'custom',
            width: '5%',
            isFilterable: false,
            renderComponent: OrganizationsStatusComponent
        }
    }
};
```

**Custom Cell Renderers**

| Component | Purpose | Module |
|-----------|---------|--------|
| `OrganizationWithTagsComponent` | Displays organization name with tags | `TableComponentsModule` |
| `OrganizationTotalEmployeesCountComponent` | Shows employee count | `TableComponentsModule` |
| `OrganizationsCurrencyComponent` | Displays organization currency | `TableComponentsModule` |
| `OrganizationsStatusComponent` | Shows organization status badge | `TableComponentsModule` |

**Data Loading Pattern**

The `_loadSmartTable()` method [apps/gauzy/src/app/pages/organizations/organizations.component.ts:284-312]() fetches data via `UsersOrganizationsService` and populates the `LocalDataSource`:

```typescript
const { items } = await this.userOrganizationService.getAll(
    ['organization', 'organization.tags', 'organization.employees'],
    { userId: this.store.userId, tenantId: this.user.tenantId }
);
const organizations = items.map((userOrg) => userOrg.organization);
this.smartTableSource.setPaging(activePage, itemsPerPage, false);
this.smartTableSource.load(organizations);
```

Sources: [apps/gauzy/src/app/pages/organizations/organizations.component.ts:135-312]()

---

## Module Dependencies and Services

The following table summarizes key services used across business modules:

| Service | Module Location | Purpose |
|---------|----------------|---------|
| `OrganizationsService` | `@gauzy/ui-core/core` | Organization CRUD |
| `OrganizationEditStore` | `@gauzy/ui-core/core` | Organization state |
| `UsersService` | `@gauzy/ui-core/core` | User management |
| `PermissionsService` | `@gauzy/ui-core/core` | Permission loading |
| `NavMenuBuilderService` | `@gauzy/ui-core/core` | Dynamic menu management |
| `IntegrationsService` | `@gauzy/ui-core/core` | External integrations |
| `ReportService` | Pages module | Report menu management |
| `AccountingTemplateService` | `@gauzy/ui-core/core` | Invoice/estimate templates |
| `OrganizationTaskSettingService` | `@gauzy/ui-core/core` | Task configuration |

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:10-19](), [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.module.ts:97-105]()

---

