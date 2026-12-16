<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 4 Frontend Application · fetched 2026-11-17 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-src/.vscode/vue3.code-snippets](ui-src/.vscode/vue3.code-snippets)
- [ui-src/components.d.ts](ui-src/components.d.ts)
- [ui-src/src/api/pro/license.ts](ui-src/src/api/pro/license.ts)
- [ui-src/src/api/user.ts](ui-src/src/api/user.ts)
- [ui-src/src/components/asyncTooltip/AsyncTooltip.vue](ui-src/src/components/asyncTooltip/AsyncTooltip.vue)
- [ui-src/src/config/app.config.ts](ui-src/src/config/app.config.ts)
- [ui-src/src/css/custom.scss](ui-src/src/css/custom.scss)
- [ui-src/src/layouts/components/tags/tagsView.vue](ui-src/src/layouts/components/tags/tagsView.vue)
- [ui-src/src/layouts/components/userInfo/userInfo.vue](ui-src/src/layouts/components/userInfo/userInfo.vue)
- [ui-src/src/layouts/normalLayout/normalLayout.vue](ui-src/src/layouts/normalLayout/normalLayout.vue)
- [ui-src/src/pages/login/loginIndex.vue](ui-src/src/pages/login/loginIndex.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplate.vue)
- [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplateDialog.vue](ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailTemplateDialog.vue)
- [ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue](ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue)
- [ui-src/src/pages/systemSetting/license/LicenseManager.vue](ui-src/src/pages/systemSetting/license/LicenseManager.vue)
- [ui-src/src/pages/systemSetting/userManager/useContextMenu.ts](ui-src/src/pages/systemSetting/userManager/useContextMenu.ts)
- [ui-src/src/router/routes.ts](ui-src/src/router/routes.ts)
- [ui-src/src/stores/routes.ts](ui-src/src/stores/routes.ts)
- [ui-src/src/stores/types.ts](ui-src/src/stores/types.ts)
- [ui-src/src/stores/user.ts](ui-src/src/stores/user.ts)

</details>



This document covers the Vue.js-based frontend application that provides both web and desktop interfaces for UZonMail. The frontend serves as the primary user interface for email management, campaign creation, system configuration, and user administration.

For backend API integration details, see [Backend Services](#3). For email processing workflows, see [Email Processing Engine](#5).

## Architecture Overview

The frontend application is built using Vue.js 3 with the Composition API, Quasar framework for UI components, and TypeScript for type safety. The architecture supports both web browser deployment and desktop application integration through WPF with WebView2.

```mermaid
graph TB
    subgraph "Frontend Architecture"
        Vue["Vue.js 3<br/>Composition API"]
        Quasar["Quasar Framework<br/>UI Components"]
        Router["Vue Router<br/>Dynamic Routing"]
        Pinia["Pinia Store<br/>State Management"]
        I18n["Vue I18n<br/>Internationalization"]
    end
    
    subgraph "Application Layers"
        Config["Configuration System<br/>app.config.ts"]
        Auth["Authentication<br/>JWT + Permissions"]
        API["HTTP Client<br/>Axios Integration"]
        Components["UI Components<br/>Reusable Elements"]
    end
    
    subgraph "Core Features"
        EmailMgmt["Email Management<br/>Outbox/Inbox/Templates"]
        SendMgmt["Campaign Management<br/>Sending Tasks"]
        UserMgmt["User Management<br/>Permissions/Roles"]
        SysMgmt["System Settings<br/>Configuration"]
    end
    
    subgraph "Deployment Targets"
        WebBrowser["Web Browser<br/>Responsive UI"]
        Desktop["Desktop App<br/>WPF + WebView2"]
    end
    
    Vue --> Quasar
    Vue --> Router
    Vue --> Pinia
    Vue --> I18n
    
    Config --> Auth
    Auth --> API
    API --> Components
    
    Components --> EmailMgmt
    Components --> SendMgmt
    Components --> UserMgmt
    Components --> SysMgmt
    
    EmailMgmt --> WebBrowser
    EmailMgmt --> Desktop
    SendMgmt --> WebBrowser
    SendMgmt --> Desktop
```

**Sources:** [ui-src/src/config/app.config.ts](), [ui-src/src/router/routes.ts](), [ui-src/src/stores/user.ts](), [ui-src/src/stores/routes.ts]()

## Configuration System

The application uses a tiered configuration system supporting development, production, and default environments. Configuration is managed through compile-time settings and runtime overrides.

| Configuration | Default | Production | Development |
|---------------|---------|------------|-------------|
| Base URL | `http://localhost:9000` | `http://localhost:22345` | `http://localhost:9000` |
| API Path | `/api/v1` | `/api/v1` | `/api/v1` |
| SignalR Hub | `/hubs/uzonMailHub` | `/hubs/uzonMailHub` | `/hubs/uzonMailHub` |
| Log Level | `info` | `info` | `debug` |

The configuration system in `app.config.ts` defines three environments with specific settings for API endpoints, logging levels, and SignalR connections.

**Sources:** [ui-src/src/config/app.config.ts:1-45]()

## Routing and Navigation

The application implements a sophisticated routing system with dynamic route loading based on user permissions and installed plugins. Routes are categorized into constant routes (always available) and dynamic routes (permission-based).

```mermaid
graph TB
    subgraph "Route Categories"
        ConstantRoutes["constantRoutes<br/>Login, Error Pages"]
        DynamicRoutes["dynamicRoutes<br/>Permission-based Features"]
        ExceptionRoutes["exceptionRoutes<br/>404 Handler"]
    end
    
    subgraph "Dynamic Route Structure"
        Dashboard["IndexHome<br/>Dashboard"]
        EmailMgmt["EmailManagement<br/>outboxManager, inboxManager"]
        Templates["TemplateManagement<br/>emailTemplates, variableManager"]
        SendMgmt["SendManage<br/>sendingTask, SendHistory"]
        Statistics["SendingStatistics<br/>AnchorReport, UnsubscribeReport"]
        Crawler["EmailCrawler<br/>TickTokDevice, CrawlerTask"]
        System["System<br/>BasicSetting, ProxyManager, UserManager"]
        Sponsor["Sponsor<br/>SponsorAuthor"]
        Help["Help<br/>StartGuide"]
    end
    
    subgraph "Permission System"
        AccessControl["access: ['professional']<br/>['enterprise']<br/>['admin']"]
        DeniesControl["denies: ['professional']<br/>['noProPlugin']"]
    end
    
    ConstantRoutes --> Router["Vue Router"]
    DynamicRoutes --> FilterByPermission["filterDynamicRoutesByAccess"]
    FilterByPermission --> Router
    ExceptionRoutes --> Router
    
    Dashboard --> Router
    EmailMgmt --> Router
    Templates --> Router
    SendMgmt --> Router
    Statistics --> AccessControl
    Crawler --> AccessControl
    System --> AccessControl
    Sponsor --> DeniesControl
    Help --> Router
```

**Dynamic Route Loading Process:**

1. **Permission Filtering**: The `filterDynamicRoutesByAccess` function in `routes.ts` evaluates each route's `access` and `denies` properties against the user's permissions
2. **Route Registration**: Filtered routes are dynamically added to the Vue Router instance
3. **Menu Generation**: The layout system generates navigation menus based on available routes

**Sources:** [ui-src/src/router/routes.ts:1-461](), [ui-src/src/stores/routes.ts:1-79]()

## State Management

The application uses Pinia for centralized state management with two primary stores: user information and route management. State is persisted using session storage for user sessions.

```mermaid
graph TB
    subgraph "User Store (useUserInfoStore)"
        UserState["State<br/>token, access, userInfo<br/>secretKey, installedPlugins"]
        UserGetters["Getters<br/>userSqlId, userId, userName<br/>isAdmin, hasProPlugin"]
        UserActions["Actions<br/>setToken, setUserInfo<br/>hasPermission, logout"]
    end
    
    subgraph "Routes Store (useRoutesStore)"
        RouteState["State<br/>isAddedDynamicRoutes<br/>loadedRoutes"]
        RouteActions["Actions<br/>addDynamicRoutes<br/>resetDynamicRoutes"]
    end
    
    subgraph "Session Storage"
        SessionData["token, access, userInfo<br/>secretKey, installedPlugins<br/>locale"]
    end
    
    UserState --> SessionData
    UserGetters --> PermissionCheck["Permission Checking<br/>hasPermission, hasPermissionOr<br/>hasDenies"]
    UserActions --> AuthFlow["Authentication Flow<br/>Login/Logout"]
    
    RouteState --> DynamicRouting["Dynamic Route Loading"]
    RouteActions --> RouteFiltering["Route Filtering by Access"]
    
    PermissionCheck --> ComponentVisibility["Component Visibility<br/>Route Access Control"]
    AuthFlow --> LoginRedirect["Login Redirect<br/>Token Management"]
```

**Key State Management Features:**

- **User Authentication**: JWT token storage and validation
- **Permission System**: Role-based access control with `hasPermission` methods
- **Plugin Detection**: Tracks installed plugins (`UZonMailProPlugin`)
- **Encryption Keys**: Manages user-specific encryption keys for SMTP passwords
- **Locale Management**: User language preferences

**Sources:** [ui-src/src/stores/user.ts:1-184](), [ui-src/src/stores/routes.ts:1-79]()

## Authentication System

The authentication system implements JWT-based authentication with role-based access control and encrypted password storage. The login process integrates with the backend API and manages user sessions.

```mermaid
graph TB
    subgraph "Login Flow"
        LoginForm["loginIndex.vue<br/>User Input Form"]
        Validation["Input Validation<br/>userId, password"]
        APICall["userLogin API<br/>SHA256 Password Hash"]
        Response["Login Response<br/>userInfo, token, access<br/>installedPlugins"]
    end
    
    subgraph "Authentication State"
        UserStore["useUserInfoStore<br/>Token Storage"]
        EncryptKeys["User Encrypt Keys<br/>MD5 Password Hash"]
        RouteReset["Route Reset<br/>Dynamic Menu Update"]
    end
    
    subgraph "Session Management"
        TokenStorage["Session Storage<br/>JWT Token"]
        PermissionCheck["Permission Validation<br/>Access Control"]
        AutoLogout["Token Expiration<br/>Automatic Logout"]
    end
    
    LoginForm --> Validation
    Validation --> APICall
    APICall --> Response
    Response --> UserStore
    UserStore --> EncryptKeys
    EncryptKeys --> RouteReset
    
    TokenStorage --> PermissionCheck
    PermissionCheck --> AutoLogout
    AutoLogout --> LoginForm
```

**Authentication Components:**

- **Login Interface**: `loginIndex.vue` provides the login form with username/password inputs
- **Password Encryption**: Passwords are hashed using SHA256 for API calls and MD5 for local encryption keys
- **Session Persistence**: User information is stored in session storage for persistence across page refreshes
- **Permission Integration**: Authentication state directly affects route availability and component visibility

**Sources:** [ui-src/src/pages/login/loginIndex.vue:1-151](), [ui-src/src/api/user.ts:1-210]()

## User Interface Components

The frontend implements a comprehensive component system using Quasar framework with custom wrapper components and reusable UI elements. The layout system provides responsive design for both web and desktop environments.

```mermaid
graph TB
    subgraph "Layout System"
        NormalLayout["normalLayout.vue<br/>Main Application Layout"]
        SinglePageLayout["singlePageLayout<br/>Standalone Pages"]
        MenuTree["menuTree<br/>Navigation Sidebar"]
        TagsView["tagsView<br/>Tab Management"]
        UserInfo["userInfo<br/>User Menu"]
    end
    
    subgraph "Core Components"
        AsyncTooltip["AsyncTooltip<br/>Dynamic Tooltip System"]
        ButtonsGroup["ButtonsGroup<br/>Action Button Sets"]
        QTableWrapper["QTableWrapper<br/>Data Table Component"]
        SearchInput["SearchInput<br/>Search Interface"]
        ContextMenu["ContextMenu<br/>Right-click Menus"]
    end
    
    subgraph "Specialized Components"
        EmailMgmtUI["Email Management<br/>outboxManager, inboxManager"]
        SendingTaskUI["Sending Task<br/>sendingTask Interface"]
        TemplateEditor["Template Editor<br/>WYSIWYG Editor"]
        LicenseManager["License Manager<br/>Feature Activation"]
    end
    
    subgraph "Form Components"
        SelectEmailBox["SelectEmailBox<br/>Email Selection"]
        SelectEmailTemplate["SelectEmailTemplate<br/>Template Selection"]
        SelectEmailData["SelectEmailData<br/>Data Import"]
        ObjectUploader["ObjectUploader<br/>File Upload"]
    end
    
    NormalLayout --> MenuTree
    NormalLayout --> TagsView
    NormalLayout --> UserInfo
    
    AsyncTooltip --> EmailMgmtUI
    ButtonsGroup --> SendingTaskUI
    QTableWrapper --> EmailMgmtUI
    SearchInput --> EmailMgmtUI
    ContextMenu --> EmailMgmtUI
    
    SelectEmailBox --> SendingTaskUI
    SelectEmailTemplate --> SendingTaskUI
    SelectEmailData --> SendingTaskUI
    ObjectUploader --> SendingTaskUI
    
    TemplateEditor --> Templates
    LicenseManager --> System
```

**Component Architecture Features:**

- **Reusable Components**: Standardized UI elements with consistent styling and behavior
- **Responsive Design**: Quasar framework provides mobile-responsive layouts
- **Context Menus**: Right-click functionality for table rows and list items
- **Async Tooltips**: Dynamic tooltip content loading for enhanced user experience
- **File Upload**: Drag-and-drop file upload with preview and validation

**Sources:** [ui-src/src/layouts/normalLayout/normalLayout.vue:1-118](), [ui-src/components.d.ts:1-43](), [ui-src/src/components/asyncTooltip/AsyncTooltip.vue:1-155]()

## Email Management Interface

The email management interface provides comprehensive tools for managing outboxes, inboxes, templates, and sending campaigns. The interface supports bulk operations, data import/export, and real-time status updates.

```mermaid
graph TB
    subgraph "Email Management Pages"
        OutboxManager["outboxManager<br/>SMTP Account Management"]
        InboxManager["inboxManager<br/>Recipient Management"]
        TemplateManager["emailTemplates<br/>Template CRUD"]
        VariableManager["variableManager<br/>Variable System"]
    end
    
    subgraph "Sending Interface"
        SendingTask["sendingTask<br/>Campaign Creation"]
        SendHistory["sendHistory<br/>Campaign History"]
        AttachmentManager["AttachmentManager<br/>File Management"]
        SendDetailTable["SendDetailTable<br/>Detailed Results"]
    end
    
    subgraph "Selection Components"
        SelectEmailBox["SelectEmailBox<br/>Email Picker"]
        SelectEmailData["SelectEmailData<br/>Data Import"]
        SelectEmailTemplate["SelectEmailTemplate<br/>Template Picker"]
        SelectEmailBoxDialog["SelectEmailBoxDialog<br/>Selection Dialog"]
    end
    
    subgraph "Advanced Features"
        ProxyManager["Proxy Management<br/>IP Rotation"]
        Statistics["Statistics Reports<br/>Analytics"]
        EmailCrawler["Email Crawler<br/>Data Collection"]
        LicenseFeatures["License Features<br/>Professional/Enterprise"]
    end
    
    OutboxManager --> SendingTask
    InboxManager --> SendingTask
    TemplateManager --> SendingTask
    VariableManager --> TemplateManager
    
    SelectEmailBox --> SendingTask
    SelectEmailData --> SendingTask
    SelectEmailTemplate --> SendingTask
    SelectEmailBoxDialog --> SelectEmailBox
    
    SendingTask --> SendHistory
    SendHistory --> SendDetailTable
    SendingTask --> AttachmentManager
    
    ProxyManager --> SendingTask
    Statistics --> LicenseFeatures
    EmailCrawler --> LicenseFeatures
```

**Email Interface Features:**

- **Campaign Creation**: `sendingTask.vue` provides a comprehensive form for creating email campaigns with subject, template, data, and recipient selection
- **Data Import**: Excel file import with validation and template download functionality
- **Template System**: WYSIWYG editor with variable substitution and preview capabilities
- **Bulk Operations**: Mass email selection and group management
- **Real-time Updates**: SignalR integration for live campaign status updates

**Sources:** [ui-src/src/pages/sendingManager/sendingTask/sendingTask.vue:1-133](), [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailBox.vue:1-132](), [ui-src/src/pages/sendingManager/sendingTask/components/SelectEmailData.vue:1-177]()

## Desktop Integration

The frontend supports desktop deployment through WPF application hosting with WebView2 integration. This allows the Vue.js application to run as a native Windows desktop application while maintaining web technologies.

```mermaid
graph TB
    subgraph "Desktop Application Stack"
        WPF["WPF Host Application<br/>Windows Desktop"]
        WebView2["WebView2 Control<br/>Chromium Engine"]
        VueApp["Vue.js Application<br/>Web Frontend"]
    end
    
    subgraph "Integration Features"
        SystemTray["System Tray<br/>Background Operation"]
        FileSystem["File System Access<br/>Local File Operations"]
        WindowManagement["Window Management<br/>Minimize/Restore"]
        Notifications["Desktop Notifications<br/>System Integration"]
    end
    
    subgraph "Shared Configuration"
        AppConfig["app.config.ts<br/>Environment Settings"]
        APIClient["HTTP Client<br/>Backend Communication"]
        LocalStorage["Browser Storage<br/>Session Persistence"]
    end
    
    WPF --> WebView2
    WebView2 --> VueApp
    
    WPF --> SystemTray
    WPF --> FileSystem
    WPF --> WindowManagement
    WPF --> Notifications
    
    VueApp --> AppConfig
    VueApp --> APIClient
    VueApp --> LocalStorage
    
    AppConfig --> APIClient
    APIClient --> Backend["Backend API<br/>HTTP/SignalR"]
```

**Desktop Integration Benefits:**

- **Native Experience**: Full Windows desktop application with taskbar integration
- **System Integration**: File system access, system tray, and desktop notifications
- **Offline Capability**: Local storage and caching for improved performance
- **Single Codebase**: Shared Vue.js application for both web and desktop deployment

**Sources:** [ui-src/src/config/app.config.ts:1-45]()

## Permission and Licensing System

The frontend implements a sophisticated permission system that integrates with the backend licensing system to control feature availability. The system supports multiple license tiers and role-based access control.

```mermaid
graph TB
    subgraph "Permission System"
        UserPermissions["User Permissions<br/>access: string[]"]
        RoutePermissions["Route Access Control<br/>access, denies properties"]
        ComponentPermissions["Component Visibility<br/>v-if permissions"]
        FeatureGates["Feature Gates<br/>License-based Access"]
    end
    
    subgraph "License Management"
        LicenseManager["LicenseManager.vue<br/>License Activation"]
        LicenseTypes["License Types<br/>Community, Professional, Enterprise"]
        PluginDetection["Plugin Detection<br/>installedPlugins array"]
        FeatureUnlocking["Feature Unlocking<br/>Dynamic Access Control"]
    end
    
    subgraph "Access Control Flow"
        LoginCheck["Login Authentication<br/>JWT Token Validation"]
        PermissionLoad["Permission Loading<br/>User Access Array"]
        RouteFilter["Route Filtering<br/>filterDynamicRoutesByAccess"]
        ComponentShow["Component Rendering<br/>Conditional Display"]
    end
    
    UserPermissions --> RoutePermissions
    RoutePermissions --> ComponentPermissions
    ComponentPermissions --> FeatureGates
    
    LicenseManager --> LicenseTypes
    LicenseTypes --> PluginDetection
    PluginDetection --> FeatureUnlocking
    
    LoginCheck --> PermissionLoad
    PermissionLoad --> RouteFilter
    RouteFilter --> ComponentShow
    
    FeatureUnlocking --> RouteFilter
    FeatureGates --> ComponentShow
```

**Permission System Features:**

- **Role-based Access**: Users have assigned roles that determine feature availability
- **License Integration**: Features are unlocked based on installed plugins and license type
- **Dynamic Menu**: Navigation menus adapt based on user permissions
- **Component Guards**: UI components check permissions before rendering
- **Route Protection**: Pages are accessible only to authorized users

**License Tiers:**

| License Type | Features | Route Access |
|--------------|----------|--------------|
| Community | Basic email sending | Core features only |
| Professional | Advanced templates, variables | `['professional']` routes |
| Enterprise | Statistics, crawling, user management | `['enterprise']` routes |

**Sources:** [ui-src/src/pages/systemSetting/license/LicenseManager.vue:1-176](), [ui-src/src/stores/user.ts:126-155](), [ui-src/src/api/pro/license.ts:1-86]()

---

