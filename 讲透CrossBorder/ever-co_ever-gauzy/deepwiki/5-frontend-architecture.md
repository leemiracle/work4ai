<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 5 Frontend Architecture · fetched 2026-11-17 -->

# Frontend Architecture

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



This document describes the Angular-based frontend architecture of the Ever Gauzy platform. It covers the web application structure, component organization, routing system, state management patterns, and UI component libraries. For backend API architecture, see [Backend Architecture](#4). For desktop-specific Electron functionality, see [Desktop Applications](#6).

## Application Structure Overview

The frontend is built as an Angular single-page application (SPA) located in [apps/gauzy/](), following a modular architecture with clear separation between core functionality, feature modules, and shared components. The application supports both web browsers and Electron desktop environments using the same codebase.

```mermaid
graph TB
    subgraph "Angular Web Application"
        AppModule["AppModule<br/>apps/gauzy/src/app/app.module.ts"]
        
        subgraph "Core Infrastructure"
            AuthModule["@auth/auth.module.ts<br/>Authentication"]
            ThemeModule["@theme/theme.module.ts<br/>Layout & Header"]
            StoreService["@gauzy/ui-core/core<br/>Store Service"]
        end
        
        subgraph "Main Application Shell"
            PagesComponent["PagesComponent<br/>apps/gauzy/src/app/pages/<br/>pages.component.ts"]
            PagesModule["PagesModule<br/>pages.module.ts"]
            PagesRoutingModule["PagesRoutingModule<br/>pages-routing.module.ts"]
        end
        
        subgraph "Feature Modules"
            OrganizationsModule["OrganizationsModule<br/>organizations/organizations.module.ts"]
            InvoicesModule["InvoicesModule<br/>invoices/invoices.module.ts"]
            EmployeesModule["EmployeesModule<br/>employees/employees.module.ts"]
            TimeTrackingModule["TimeTrackingModule<br/>time-tracking/time-tracking.module.ts"]
            TasksModule["TasksModule<br/>tasks/tasks.module.ts"]
        end
        
        subgraph "Shared Libraries"
            UICore["@gauzy/ui-core<br/>packages/ui-core"]
            Contracts["@gauzy/contracts<br/>packages/contracts"]
            SharedComponents["@gauzy/ui-core/shared<br/>Reusable Components"]
        end
    end
    
    AppModule --> AuthModule
    AppModule --> ThemeModule
    AppModule --> PagesModule
    
    PagesComponent --> PagesRoutingModule
    PagesModule --> OrganizationsModule
    PagesModule --> InvoicesModule
    PagesModule --> EmployeesModule
    PagesModule --> TimeTrackingModule
    PagesModule --> TasksModule
    
    PagesComponent --> StoreService
    ThemeModule --> StoreService
    
    OrganizationsModule --> UICore
    OrganizationsModule --> SharedComponents
    InvoicesModule --> UICore
    
    UICore --> Contracts
    SharedComponents --> Contracts
```

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:1-360](), [apps/gauzy/src/app/pages/pages-routing.module.ts:1-20](), Diagram 3 from high-level architecture

## Application Shell and PagesComponent

The `PagesComponent` serves as the main application shell that wraps all authenticated routes. It is responsible for initializing the navigation menu, loading user permissions, setting up organization context, and providing the layout structure.

```mermaid
graph TB
    subgraph "PagesComponent Lifecycle"
        RouteData["route.data<br/>User Data from Resolver"]
        NgOnInit["ngOnInit()<br/>Initialize Entry Point"]
        CreateEntryPoint["_createEntryPoint()<br/>Load User & Permissions"]
        
        subgraph "Reactive Subscriptions"
            SelectedOrg["store.selectedOrganization$<br/>Organization Changes"]
            UserRolePerms["store.userRolePermissions$<br/>Permission Updates"]
            ReportMenuItems["reportService.menuItems$<br/>Report Menu Changes"]
        end
        
        subgraph "Menu Building"
            GetReportsMenus["getReportsMenus()<br/>Fetch Report Definitions"]
            AddOrgReportItems["addOrRemoveOrganizationReportsMenuItems()<br/>Dynamic Menu Items"]
            AddOrgManageItem["addOrganizationManageMenuItem()<br/>Manage Link"]
            AddTasksNavItems["addTasksNavigationMenuItems()<br/>My Tasks Link"]
            RemoveOrgReportItems["removeOrganizationReportsMenuItems()<br/>Cleanup Old Items"]
        end
        
        subgraph "Integration Setup"
            GetIntegrationSettings["getIntegrationEntitySettings()<br/>Load AI Integration"]
        end
        
        subgraph "Services Used"
            UsersService["UsersService<br/>getMe()"]
            PermissionsService["PermissionsService<br/>loadPermissions()"]
            NavMenuBuilderService["NavMenuBuilderService<br/>addNavMenuItem()"]
            NgxPermissionsService["NgxPermissionsService<br/>loadPermissions()"]
        end
    end
    
    RouteData --> NgOnInit
    NgOnInit --> CreateEntryPoint
    CreateEntryPoint --> UsersService
    CreateEntryPoint --> PermissionsService
    
    SelectedOrg --> GetReportsMenus
    SelectedOrg --> GetIntegrationSettings
    SelectedOrg --> RemoveOrgReportItems
    SelectedOrg --> AddOrgManageItem
    
    GetReportsMenus --> ReportMenuItems
    ReportMenuItems --> AddOrgReportItems
    AddOrgReportItems --> NavMenuBuilderService
    
    UserRolePerms --> NgxPermissionsService
```

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:37-359]()

### Component Template and Layout

The `PagesComponent` template provides a minimal wrapper that delegates layout responsibilities to the theme module:

```typescript
// apps/gauzy/src/app/pages/pages.component.ts:27-33
template: `
    @if (!!menu && user) {
        <ngx-one-column-layout>
            <ga-main-nav-menu></ga-main-nav-menu>
            <router-outlet></router-outlet>
        </ngx-one-column-layout>
    }
`
```

The component only renders when both `menu` and `user` are available, ensuring the application shell doesn't display until initialization is complete. The `<ga-main-nav-menu>` component provides the navigation sidebar, while `<router-outlet>` hosts the routed feature components.

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:27-34]()

### Entry Point Initialization

The `_createEntryPoint()` method is the core initialization sequence that runs after authentication:

| Step | Method Call | Purpose |
|------|-------------|---------|
| 1 | `usersService.getMe()` | Fetch current user with relations: role, tenant, feature organizations |
| 2 | `authStrategy.electronAuthentication()` | Pass authentication tokens to Electron main process |
| 3 | Tenant validation | Redirect to onboarding if user has no `tenantId` |
| 4 | `store.user = user` | Set global user context |
| 5 | `permissionsService.loadPermissions()` | Load role-based permissions |
| 6 | Feature tenant setup | Extract tenant-level feature flags |

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:324-353]()

### Dynamic Navigation Menu System

The component dynamically builds navigation menus based on:

1. **Organization-specific report menus**: Menu items are uniquely identified by `${reportId}-${organizationId}-${tenantId}` to support multi-tenant navigation.
2. **Permission-based menu items**: Items like "My Tasks" are only added if the user has required permissions.
3. **Organization management link**: Dynamically generated based on selected organization ID.

The menu system uses `NavMenuBuilderService` which provides:
- `addNavMenuItem(item, sectionId, afterItemId?)` - Adds items to specific menu sections
- `removeNavMenuItems(itemIds[], sectionId)` - Removes items by ID

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:182-279](), [apps/gauzy/src/app/pages/pages.component.ts:10-21]()

## Routing Architecture

The routing system uses Angular Router with lazy loading for feature modules, permission guards for authorization, and resolvers for pre-fetching data.

```mermaid
graph LR
    subgraph "Routing Configuration"
        PagesRoutingModule["PagesRoutingModule<br/>pages-routing.module.ts"]
        GetPagesRoutes["getPagesRoutes()<br/>pages.routes.ts"]
        PageRouteRegistryService["PageRouteRegistryService<br/>@gauzy/ui-core/core"]
    end
    
    subgraph "Route Guards"
        PermissionsGuard["PermissionsGuard<br/>Check PermissionsEnum"]
        AuthGuard["AuthGuard<br/>Verify JWT Token"]
    end
    
    subgraph "Feature Routes"
        OrganizationsRoute["/pages/organizations<br/>OrganizationsComponent"]
        OrganizationsEditRoute["/pages/organizations/edit/:id<br/>Lazy Load Module"]
        InvoicesRoute["/pages/invoices<br/>InvoicesComponent"]
        InvoiceAddRoute["/pages/invoices/add<br/>InvoiceAddComponent"]
        InvoiceEditRoute["/pages/invoices/edit/:id<br/>InvoiceEditComponent"]
    end
    
    subgraph "Route Data"
        PermissionsData["data.permissions.only<br/>Required Permissions"]
        SelectorsData["data.selectors<br/>Header Selector Config"]
        ResolverData["resolve.dates<br/>DateRangePickerResolver"]
    end
    
    PagesRoutingModule --> GetPagesRoutes
    GetPagesRoutes --> PageRouteRegistryService
    PageRouteRegistryService --> OrganizationsRoute
    PageRouteRegistryService --> InvoicesRoute
    
    OrganizationsRoute --> PermissionsGuard
    OrganizationsRoute --> PermissionsData
    OrganizationsRoute --> SelectorsData
    
    InvoiceAddRoute --> PermissionsGuard
    InvoiceEditRoute --> ResolverData
```

**Sources:** [apps/gauzy/src/app/pages/pages-routing.module.ts:1-20](), [apps/gauzy/src/app/pages/organizations/organizations-routing.module.ts:1-40](), [apps/gauzy/src/app/pages/invoices/invoices-routing.module.ts:1-194]()

### Route Configuration Pattern

Routes are configured using a factory function pattern with dependency injection:

```typescript
// pages-routing.module.ts:10-16
providers: [
    {
        provide: ROUTES,
        useFactory: (pageRouteRegistryService: PageRouteRegistryService) =>
            getPagesRoutes(pageRouteRegistryService),
        deps: [PageRouteRegistryService],
        multi: true
    }
]
```

This pattern allows dynamic route registration where plugins and feature modules can register routes at runtime through `PageRouteRegistryService`.

**Sources:** [apps/gauzy/src/app/pages/pages-routing.module.ts:9-17]()

### Permission-Based Route Protection

Routes use `PermissionsGuard` with declarative permission requirements:

```typescript
// organizations-routing.module.ts:12-28
{
    path: '',
    component: OrganizationsComponent,
    canActivate: [PermissionsGuard],
    data: {
        permissions: {
            only: [PermissionsEnum.ALL_ORG_VIEW],
            redirectTo
        },
        selectors: {
            project: false,
            team: false,
            employee: false,
            organization: false,
            date: false
        }
    }
}
```

The `data.selectors` configuration controls which header selector dropdowns are visible for that route.

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations-routing.module.ts:11-29]()

### Lazy Loading Pattern

Feature modules are lazy-loaded using dynamic imports:

```typescript
// organizations-routing.module.ts:30-33
{
    path: 'edit',
    loadChildren: () => import('./edit-organization/edit-organization.module')
        .then((m) => m.EditOrganizationModule)
}
```

This reduces the initial bundle size and improves load time by loading modules only when their routes are accessed.

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations-routing.module.ts:30-33]()

## State Management with Store Service

The application uses a centralized `Store` service from `@gauzy/ui-core/core` for global state management. This service provides reactive state through RxJS observables that components subscribe to.

### Store Service Observables

| Observable | Type | Purpose |
|-----------|------|---------|
| `user$` | `Observable<IUser>` | Current authenticated user |
| `selectedOrganization$` | `Observable<IOrganization>` | Currently selected organization |
| `userRolePermissions$` | `Observable<IRolePermission[]>` | User's role-based permissions |
| `selectedEmployee$` | `Observable<IEmployee>` | Currently selected employee |
| `selectedProject$` | `Observable<IProject>` | Currently selected project |
| `selectedTeam$` | `Observable<IOrganizationTeam>` | Currently selected team |

Components subscribe to these observables using RxJS operators and `untilDestroyed()` for automatic cleanup:

```typescript
// Example from pages.component.ts:101-111
this._store.userRolePermissions$
    .pipe(
        filter((permissions: IRolePermission[]) => isNotEmpty(permissions)),
        map((permissions) => permissions.map(({ permission }) => permission)),
        tap((permissions) => {
            this._ngxPermissionsService.flushPermissions();
            this._ngxPermissionsService.loadPermissions(permissions);
        }),
        untilDestroyed(this)
    )
    .subscribe();
```

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:101-111](), [apps/gauzy/src/app/pages/pages.component.ts:77-111]()

### State Change Patterns

The application uses several patterns for reacting to state changes:

**1. Distinct Until Changed with Pairwise**
```typescript
// pages.component.ts:77-88
this._store.selectedOrganization$
    .pipe(
        filter((organization: IOrganization) => !!organization),
        distinctUntilChange(),
        pairwise(), // Pair current with previous value
        tap(([previousOrganization]: [IOrganization, IOrganization]) => {
            this.removeOrganizationReportsMenuItems(previousOrganization);
        }),
        untilDestroyed(this)
    )
    .subscribe();
```

This pattern allows cleanup actions based on the previous state value.

**2. Chained Actions**
```typescript
// pages.component.ts:90-99
this._store.selectedOrganization$
    .pipe(
        filter((organization: IOrganization) => !!organization),
        distinctUntilChange(),
        tap((organization: IOrganization) => (this.organization = organization)),
        tap(() => this.getReportsMenus()),
        tap(() => this.getIntegrationEntitySettings()),
        untilDestroyed(this)
    )
    .subscribe();
```

Multiple `tap` operators execute sequential side effects when state changes.

**Sources:** [apps/gauzy/src/app/pages/pages.component.ts:77-99]()

## Component Organization Patterns

Feature components follow consistent organizational patterns with three primary component types:

### 1. List/Grid Components

List components display collections of entities using smart tables or card grids.

```mermaid
graph TB
    subgraph "OrganizationsComponent Pattern"
        Component["OrganizationsComponent<br/>organizations.component.ts"]
        Template["organizations.component.html<br/>Smart Table + Card Grid"]
        
        subgraph "Data Management"
            SmartTableSource["LocalDataSource<br/>angular2-smart-table"]
            SettingsSmartTable["settingsSmartTable<br/>Column Configuration"]
            Organizations["organizations: IOrganization[]<br/>Grid Data"]
        end
        
        subgraph "UI Patterns"
            LayoutToggle["dataLayoutStyle<br/>TABLE | CARDS_GRID"]
            Pagination["PaginationFilterBaseComponent<br/>Inherited Pagination"]
            ActionButtons["actionButtons Template<br/>View | Edit | Delete"]
        end
        
        subgraph "Custom Renderers"
            OrgWithTags["OrganizationWithTagsComponent<br/>Custom Cell Renderer"]
            OrgCurrency["OrganizationsCurrencyComponent<br/>Custom Cell Renderer"]
            OrgStatus["OrganizationsStatusComponent<br/>Custom Cell Renderer"]
            EmployeeCount["OrganizationTotalEmployeesCountComponent<br/>Custom Cell Renderer"]
        end
        
        subgraph "Services"
            UserOrgService["UsersOrganizationsService<br/>getAll()"]
            OrgService["OrganizationsService<br/>create() | delete()"]
            DialogService["NbDialogService<br/>open()"]
        end
    end
    
    Component --> SmartTableSource
    Component --> Organizations
    Component --> LayoutToggle
    
    Template --> SmartTableSource
    Template --> Organizations
    Template --> ActionButtons
    
    SettingsSmartTable --> OrgWithTags
    SettingsSmartTable --> OrgCurrency
    SettingsSmartTable --> OrgStatus
    SettingsSmartTable --> EmployeeCount
    
    Component --> UserOrgService
    Component --> OrgService
    Component --> DialogService
```

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.component.ts:1-336](), [apps/gauzy/src/app/pages/organizations/organizations.component.html:1-90]()

#### Smart Table Configuration

Smart tables are configured with custom cell renderers for complex displays:

```typescript
// organizations.component.ts:144-153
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
    // ... more columns
}
```

The `componentInitFunction` passes row data to the renderer component, allowing complex displays with tags, badges, and formatted values.

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.component.ts:144-184]()

#### Dual View Support (Table and Card Grid)

Components support switching between table and card grid layouts:

```html
<!-- organizations.component.html:16-39 -->
@if (dataLayoutStyle === componentLayoutStyleEnum.TABLE) {
    <angular2-smart-table [settings]="settingsSmartTable" [source]="smartTableSource">
    </angular2-smart-table>
} @else {
    <ga-card-grid [settings]="settingsSmartTable" [source]="organizations">
    </ga-card-grid>
}
```

The layout style is persisted in `Store` via `ComponentEnum` and retrieved on initialization.

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.component.html:16-39](), [apps/gauzy/src/app/pages/organizations/organizations.component.ts:114-128]()

### 2. Edit Components with Tab Navigation

Edit components use `NbRouteTabset` for multi-tab settings interfaces.

```mermaid
graph TB
    subgraph "Edit Organization Pattern"
        EditComponent["EditOrganizationComponent<br/>edit-organization.component.ts"]
        EditSettingsComponent["EditOrganizationSettingsComponent<br/>edit-organization-settings.component.ts"]
        
        subgraph "Tab Components"
            MainTab["EditOrganizationMainComponent<br/>Basic Info"]
            LocationTab["EditOrganizationLocationComponent<br/>Address & Map"]
            SettingsTab["EditOrganizationOtherSettingsComponent<br/>Configuration"]
        end
        
        subgraph "Route Configuration"
            MainRoute["/pages/organizations/edit/:id/main"]
            LocationRoute["/pages/organizations/edit/:id/location"]
            SettingsRoute["/pages/organizations/edit/:id/settings"]
        end
        
        subgraph "Data Flow"
            RouteData["route.data<br/>Organization Resolver"]
            StoreOrg["store.selectedOrganization$<br/>Observable"]
            LocalOrg["organization: IOrganization<br/>Component Property"]
        end
    end
    
    EditComponent --> EditSettingsComponent
    EditSettingsComponent --> MainTab
    EditSettingsComponent --> LocationTab
    EditSettingsComponent --> SettingsTab
    
    MainRoute --> MainTab
    LocationRoute --> LocationTab
    SettingsRoute --> SettingsTab
    
    RouteData --> LocalOrg
    StoreOrg --> LocalOrg
    EditComponent --> LocalOrg
```

**Sources:** [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.ts:1-92](), [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.component.ts:1-76]()

#### Tab Configuration

Tabs are defined as `NbRouteTab[]` objects with internationalization:

```typescript
// edit-organization-settings.component.ts:42-65
loadTabs() {
    this.tabs = [
        {
            title: this.getTranslation('ORGANIZATIONS_PAGE.MAIN'),
            icon: 'person-outline',
            responsive: true,
            route: this.getRoute('main'),
            queryParamsHandling: 'merge'
        },
        {
            title: this.getTranslation('ORGANIZATIONS_PAGE.LOCATION'),
            icon: 'pin-outline',
            responsive: true,
            route: this.getRoute('location'),
            queryParamsHandling: 'merge'
        },
        // ... more tabs
    ];
}
```

Tabs automatically update on language changes through translation service subscription.

**Sources:** [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.component.ts:42-75]()

#### Organization Synchronization

Edit components synchronize organization data from multiple sources:

1. **Route Data**: Initial organization from route resolver
2. **Store Observable**: Updates when user switches organizations
3. **Navigation Logic**: Automatically navigates to maintain the correct tab when organization changes

```typescript
// edit-organization.component.ts:54-69
ngAfterViewInit(): void {
    this.store.selectedOrganization$
        .pipe(
            filter((organization: IOrganization) => !!organization),
            debounceTime(200),
            distinctUntilChange(),
            tap((organization: IOrganization) => {
                this.router.navigate([
                    '/pages/organizations/edit',
                    organization.id,
                    this.route.firstChild.snapshot.routeConfig.path
                ]);
            }),
            untilDestroyed(this)
        )
        .subscribe();
}
```

**Sources:** [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.ts:54-70]()

### 3. Dialog-Based Mutation Components

CRUD operations use modal dialogs for create/update forms, following a consistent pattern:

```typescript
// organizations.component.ts:199-229
async addOrganization() {
    try {
        const dialog = this.dialogService.open(OrganizationsMutationComponent);
        const data = await firstValueFrom(dialog.onClose);
        
        if (data) {
            this.loading = true;
            const organization = await this.organizationsService.create(data);
            
            if (organization) {
                this._organizationEditStore.organizationAction = {
                    organization,
                    action: CrudActionEnum.CREATED
                };
                this.toastrService.success('NOTES.ORGANIZATIONS.ADD_NEW_ORGANIZATION', 
                    { name: organization.name });
            }
            
            this._refresh$.next(true);
            this.subject$.next(true);
        }
    } catch (error) {
        this.errorHandler.handleError(error);
    } finally {
        this.loading = false;
    }
}
```

This pattern includes:
1. Opening modal with `NbDialogService`
2. Awaiting result with `firstValueFrom()`
3. Calling service method to persist
4. Updating edit store with action type
5. Displaying toast notification
6. Triggering refresh via Subject
7. Error handling and loading state management

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.component.ts:199-230]()

## Shared Component Libraries

The application uses shared component libraries from `@gauzy/ui-core/shared` for consistent UI patterns.

### Key Shared Components

| Component | Module | Purpose |
|-----------|--------|---------|
| `SmartDataViewLayoutModule` | Provides layout toggle controls for table/grid views |
| `CardGridModule` | `ga-card-grid` | Grid layout with infinite scroll |
| `PaginationFilterBaseComponent` | Base class | Provides pagination logic for list components |
| `OrganizationsMutationModule` | `OrganizationsMutationComponent` | Create/edit organization dialog |
| `DeleteConfirmationComponent` | Shared | Generic delete confirmation dialog |
| `TableComponentsModule` | Various cell renderers | Custom smart table renderers |
| `ImageUploaderModule` | `ga-image-uploader` | Image upload with preview |
| `EmployeeMultiSelectModule` | Employee picker | Multi-select employee dropdown |
| `TagsColorInputModule` | Tag management | Color-coded tag input |
| `LeafletMapModule` | Map display | Location picker with Leaflet |

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.module.ts:19-31](), [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.module.ts:33-50]()

### Smart Table Custom Cell Renderers

Custom cell renderers extend `angular2-smart-table` with complex displays:

```typescript
// Example renderer registration
{
    type: 'custom',
    renderComponent: OrganizationWithTagsComponent,
    componentInitFunction: (instance: OrganizationWithTagsComponent, cell: Cell) => {
        instance.rowData = cell.getRow().getData();
        instance.value = cell.getRawValue();
    }
}
```

Common custom renderers include:
- `OrganizationWithTagsComponent` - Display organization name with tags
- `OrganizationsCurrencyComponent` - Format currency values
- `OrganizationsStatusComponent` - Status badges
- `OrganizationTotalEmployeesCountComponent` - Employee counts with icons

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.component.ts:148-182](), [apps/gauzy/src/app/pages/organizations/organizations.module.ts:36-41]()

## Module Dependencies

Angular feature modules follow a consistent dependency pattern:

```mermaid
graph TB
    subgraph "Feature Module Structure"
        FeatureModule["OrganizationsModule"]
        RoutingModule["OrganizationsRoutingModule"]
        Components["Components[]<br/>declarations"]
        Services["Services[]<br/>providers"]
        
        subgraph "Nebular UI Imports"
            NbCardModule["NbCardModule"]
            NbButtonModule["NbButtonModule"]
            NbIconModule["NbIconModule"]
            NbDialogModule["NbDialogModule.forChild()"]
        end
        
        subgraph "Shared Module Imports"
            SmartDataViewLayoutModule["SmartDataViewLayoutModule"]
            CardGridModule["CardGridModule"]
            TableComponentsModule["TableComponentsModule"]
            OrganizationsMutationModule["OrganizationsMutationModule"]
        end
        
        subgraph "Third-Party Imports"
            TranslateModule["TranslateModule.forChild()"]
            NgxPermissionsModule["NgxPermissionsModule.forChild()"]
        end
        
        subgraph "Core Services"
            OrganizationService["OrganizationsService"]
            ToastrService["ToastrService"]
            ErrorHandlingService["ErrorHandlingService"]
        end
    end
    
    FeatureModule --> RoutingModule
    FeatureModule --> Components
    FeatureModule --> Services
    
    FeatureModule --> NbCardModule
    FeatureModule --> NbButtonModule
    FeatureModule --> NbDialogModule
    
    FeatureModule --> SmartDataViewLayoutModule
    FeatureModule --> CardGridModule
    FeatureModule --> TableComponentsModule
    
    FeatureModule --> TranslateModule
    FeatureModule --> NgxPermissionsModule
    
    Components --> OrganizationService
    Components --> ToastrService
```

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.module.ts:1-84]()

### Module Import Patterns

**1. Nebular Theme Modules**
```typescript
imports: [
    NbCardModule,
    NbButtonModule,
    NbIconModule,
    NbDialogModule.forChild(),  // forChild() for lazy-loaded modules
    // ...
]
```

**2. Translation Support**
```typescript
imports: [
    TranslateModule.forChild()  // Enables i18n in feature module
]
```

**3. Permission Guards**
```typescript
imports: [
    NgxPermissionsModule.forChild()  // Enables *ngxPermissionsOnly directive
]
```

**Sources:** [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization-settings/edit-organization-settings.module.ts:57-96]()

## Styling and Theming

Components use SCSS with Nebular theme functions for consistent theming:

```scss
// edit-organization.component.scss:6-7
:host .card-scroll {
    background-color: nb-theme(gauzy-card-2);
}
```

Common theme functions:
- `nb-theme(property-name)` - Access theme variables
- `@include nb-ltr(property, value)` - Left-to-right styles
- `@include nb-rtl(property, value)` - Right-to-left styles for i18n

**Sources:** [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.scss:1-148]()

### Responsive Design Patterns

Components use media queries and flexbox for responsive layouts:

```scss
// edit-organization.component.scss:132-140
@include respond(sm) {
    .header .header-container {
        flex-direction: column;
        align-items: flex-start;
    }
    .org-image {
        margin-bottom: 10px;
    }
}
```

The `@include respond(sm)` mixin applies styles for small screens.

**Sources:** [apps/gauzy/src/app/pages/organizations/edit-organization/edit-organization.component.scss:132-140]()

## Component Lifecycle and Cleanup

Components use `@UntilDestroy` decorator with `untilDestroyed()` operator for automatic subscription cleanup:

```typescript
@UntilDestroy({ checkProperties: true })
@Component({ /* ... */ })
export class OrganizationsComponent implements OnDestroy {
    
    ngAfterViewInit() {
        this.subject$
            .pipe(
                debounceTime(300),
                tap(() => this._loadSmartTable()),
                untilDestroyed(this)  // Automatically unsubscribes on destroy
            )
            .subscribe();
    }
    
    ngOnDestroy() {
        // Additional cleanup if needed
    }
}
```

The `untilDestroyed(this)` operator ensures all subscriptions complete when the component is destroyed, preventing memory leaks.

**Sources:** [apps/gauzy/src/app/pages/organizations/organizations.component.ts:32-334](), [apps/gauzy/src/app/pages/pages.component.ts:23-359]()

---

