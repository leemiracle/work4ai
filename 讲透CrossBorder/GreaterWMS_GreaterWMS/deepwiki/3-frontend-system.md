<!-- source: DeepWiki mcp.deepwiki.com · repo GreaterWMS/GreaterWMS · page 3 Frontend System · fetched 2026-11-17 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [templates/dist/spa/index.html](templates/dist/spa/index.html)
- [templates/package.json](templates/package.json)
- [templates/src/boot/axios_request.js](templates/src/boot/axios_request.js)
- [templates/src/i18n/ja/index.js](templates/src/i18n/ja/index.js)
- [templates/src/i18n/zh-hans/index.js](templates/src/i18n/zh-hans/index.js)
- [templates/src/i18n/zh-hant/index.js](templates/src/i18n/zh-hant/index.js)
- [templates/src/layouts/MainLayout.vue](templates/src/layouts/MainLayout.vue)
- [templates/src/pages/Index.vue](templates/src/pages/Index.vue)
- [templates/src/pages/dashboard/dashboard.vue](templates/src/pages/dashboard/dashboard.vue)
- [templates/src/pages/goods/goodslist.vue](templates/src/pages/goods/goodslist.vue)
- [templates/src/pages/inbound/asn.vue](templates/src/pages/inbound/asn.vue)
- [templates/src/pages/outbound/dn.vue](templates/src/pages/outbound/dn.vue)
- [templates/src/pages/staff/stafflist.vue](templates/src/pages/staff/stafflist.vue)
- [templates/src/router/routes.js](templates/src/router/routes.js)

</details>



This document outlines the frontend architecture of GreaterWMS, a warehouse management system built using Vue.js and the Quasar framework. It explains the core components, structure, and functionality of the web interface that users interact with. For information about the backend system, see [Backend System](#2).

## 1. Architecture Overview

The GreaterWMS frontend is built as a single-page application (SPA) using Vue.js and Quasar Framework. It communicates with the backend through RESTful API endpoints and is designed to be responsive, supporting web, mobile, and desktop interfaces.

```mermaid
flowchart TB
    subgraph "Frontend Architecture"
        WebUI["Vue.js/Quasar UI"]
        Router["Vue Router"]
        Store["State Management"]
        i18n["Internationalization"]
        APIClient["Axios API Client"]
        
        WebUI --> Router
        WebUI --> Store
        WebUI --> i18n
        WebUI --> APIClient
        
        subgraph "Views/Pages"
            Dashboard["Dashboard"]
            Inbound["Inbound Management"]
            Outbound["Outbound Management"]
            Stock["Stock Management"]
            Goods["Goods Management"]
            Settings["Settings/Configuration"]
        end
        
        Router --> Views/Pages
        
        subgraph "Components"
            Layout["MainLayout"]
            Tables["Data Tables"]
            Forms["Input Forms"]
            Dialogs["Dialog Boxes"]
            Charts["Charts/Reports"]
        end
        
        WebUI --> Components
        
        APIClient --> |"HTTP Requests"|Backend["Backend API"]
    end
```

Sources:
- [templates/src/layouts/MainLayout.vue]()
- [templates/src/router/routes.js]()
- [templates/src/boot/axios_request.js]()
- [templates/package.json]()

## 2. Key Technologies

The frontend is built using the following key technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| Vue.js | ^2.x | JavaScript framework for building user interfaces |
| Quasar | ^1.15.23 | UI component library and framework based on Vue.js |
| Axios | ^0.21.2 | Promise-based HTTP client for API requests |
| Vue Router | (Quasar bundled) | Official router for Vue.js applications |
| Vue I18n | ^8.24.4 | Internationalization plugin for Vue.js |
| ECharts | ^5.2.1 | Interactive charting and visualization library |
| Dexie | ^3.0.3 | IndexedDB wrapper for client-side storage |

Sources:
- [templates/package.json:12-39]()

## 3. Application Structure

The application is structured around a main layout that includes a header, a side menu, and a content area where different pages are rendered based on the current route.

```mermaid
flowchart TB
    subgraph "MainLayout"
        Header["Header Component<br>(Navigation, Language, User)"]
        Drawer["Side Drawer<br>(Menu Navigation)"]
        Content["Page Container<br>(Router View)"]
        Dialogs["Dialog Components<br>(Login, Register, etc.)"]
        
        Header --> Content
        Drawer --> Content
    end
    
    subgraph "Page Components"
        Index["Index/Home"]
        Dashboard["Dashboard Pages"]
        Inbound["Inbound Pages"]
        Outbound["Outbound Pages"]
        Stock["Stock Pages"]
        Goods["Goods Pages"]
        BaseInfo["BaseInfo Pages"]
        Warehouse["Warehouse Pages"]
        Finance["Finance Pages"]
        Staff["Staff Pages"]
        Driver["Driver Pages"]
        Upload["Upload Center"]
        Download["Download Center"]
    end
    
    Content --> Page Components
```

Sources:
- [templates/src/layouts/MainLayout.vue:1-472]()
- [templates/src/router/routes.js:1-350]()

### 3.1 Main Layout Components

The `MainLayout.vue` component serves as the shell of the application and contains:

1. **Header Bar** - Contains the site title, language selector, and user authentication controls
2. **Side Drawer** - The main navigation menu for the application
3. **Page Container** - Where the router view renders the current page component
4. **Dialog Components** - Modals for login, registration, and user settings

Sources:
- [templates/src/layouts/MainLayout.vue:6-291]()

### 3.2 Routing System

The application uses Vue Router to manage navigation. The routes are defined in `routes.js` and are structured hierarchically to match the application's module organization.

```mermaid
flowchart TB
    Root["/ (Root)"] --> Index["Index Page"]
    Root --> Dashboard["dashboard/*"]
    Root --> Inbound["inbound/*"]
    Root --> Outbound["outbound/*"]
    Root --> Stock["stock/*"]
    Root --> Goods["goods/*"]
    Root --> BaseInfo["baseinfo/*"]
    Root --> Warehouse["warehouse/*"]
    Root --> Finance["finance/*"]
    Root --> Staff["staff/*"]
    Root --> Driver["driver/*"]
    Root --> Upload["uploadcenter/*"]
    Root --> Download["downloadcenter/*"]
    
    Dashboard --> |"outbounddashboard<br>inbounddashboard<br>inboundAndOutbound"| DashboardPages["Dashboard Pages"]
    Inbound --> |"asn, predeliverystock,<br>preloadstock, presortstock,<br>sortstock, shortage, more,<br>asnfinish"| InboundPages["Inbound Pages"]
    Outbound --> |"dn, freshorder, neworder,<br>pickstock, pickedstock,<br>pickinglist, shippedstock,<br>backorder, pod"| OutboundPages["Outbound Pages"]
    Stock --> |"stocklist, stockbinlist,<br>emptybin, occupiedbin,<br>cyclecount, cyclecountrecorder,<br>handcount, handcountrecorder"| StockPages["Stock Pages"]
    Goods --> |"goodslist, goodsunit,<br>goodsclass, goodsbrand,<br>goodscolor, goodsspecs,<br>goodsshape, goodsorigin"| GoodsPages["Goods Pages"]
```

Sources:
- [templates/src/router/routes.js:1-350]()
- [templates/src/pages/Index.vue]()
- [templates/src/pages/dashboard/dashboard.vue]()

## 4. State Management and API Communication

### 4.1 API Communication

The frontend communicates with the backend using Axios, a promise-based HTTP client. API requests are centralized in the `axios_request.js` file, which provides methods for different types of HTTP requests (GET, POST, PUT, DELETE) with proper authentication handling.

```mermaid
sequenceDiagram
    participant Component as Vue Component
    participant API as axios_request.js
    participant Backend as Backend API
    
    Component->>API: Call API method (get, post, etc.)
    API->>API: Add Authentication Headers
    API->>Backend: Send HTTP Request
    Backend-->>API: Response Data
    API->>API: Process Response/Handle Errors
    API-->>Component: Return Processed Data
```

Sources:
- [templates/src/boot/axios_request.js:16-328]()

### 4.2 Request Interceptors

The application uses Axios interceptors to add authentication tokens and process responses, including error handling:

1. **Request Interceptors** - Add authentication headers and language preferences
2. **Response Interceptors** - Process responses, handle errors, and display notifications

Sources:
- [templates/src/boot/axios_request.js:46-190]()

## 5. Authentication System

The frontend includes a comprehensive authentication system that supports both user and admin login methods.

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        Login["Login Component"] --> |"User Login"| UserAuth["Staff Authentication<br>(OpenID + Check Code)"]
        Login --> |"Admin Login"| AdminAuth["Admin Authentication<br>(Username + Password)"]
        
        UserAuth --> |"Success"| StoreToken["Store Authentication<br>in LocalStorage"]
        AdminAuth --> |"Success"| StoreToken
        
        StoreToken --> AuthState["Set Authentication State"]
        AuthState --> ProtectedRoutes["Access Protected Routes"]
        
        Login --> |"New User"| Register["Register Component"]
        Register --> |"Success"| StoreToken
    end
```

The authentication process:

1. Users can log in as regular users with OpenID and check code or as administrators with username and password
2. After successful authentication, the token is stored in LocalStorage
3. The token is included in subsequent API requests via the Axios interceptors
4. The authentication state is maintained using LocalStorage

Sources:
- [templates/src/layouts/MainLayout.vue:484-727]()
- [templates/src/layouts/MainLayout.vue:809-932]()

## 6. Internationalization (i18n)

The application supports multiple languages through the Vue I18n plugin. The language files are stored in the `i18n` directory, and the current language can be changed through the UI.

```mermaid
flowchart TB
    subgraph "Internationalization System"
        i18nPlugin["Vue I18n Plugin"]
        
        subgraph "Language Files"
            EN["en-US (English)"]
            ZH-HANS["zh-hans (Chinese Simplified)"]
            ZH-HANT["zh-hant (Chinese Traditional)"]
            JA["ja (Japanese)"]
            Other["Other Languages<br>(French, Portuguese, Spanish, etc.)"]
        end
        
        i18nPlugin --> Language Files
        
        UI["Language Selector UI"] --> |"Change Language"| StoreLocale["Store in LocalStorage"]
        StoreLocale --> LoadLanguage["Load Language File"]
        LoadLanguage --> i18nPlugin
        
        Component["Vue Components"] --> |"$t('key')"| i18nPlugin
        i18nPlugin --> |"Translated Text"| Component
    end
```

Key features of the i18n implementation:

1. Support for multiple languages (English, Chinese, Japanese, etc.)
2. Language selection in the UI
3. Language preference stored in LocalStorage
4. Translation keys organized by functional areas
5. Translation function accessible via `$t('key')` in components

Sources:
- [templates/src/layouts/MainLayout.vue:155-183]()
- [templates/src/i18n/zh-hans/index.js:1-50]()
- [templates/src/i18n/ja/index.js:1-50]()
- [templates/src/i18n/zh-hant/index.js:1-50]()

## 7. UI Components and Page Structure

The UI is built using Quasar components and follows a consistent structure across different functional areas.

### 7.1 Common Page Structure

Most data management pages follow this pattern:

1. **Table Component** - Displays the list of items with pagination
2. **Action Buttons** - For actions like add, edit, delete, refresh
3. **Search/Filter** - For filtering the data
4. **Forms** - For creating and editing items, usually in dialog boxes

```mermaid
flowchart TB
    subgraph "Typical Data Page Structure"
        Header["Page Header<br>(Title, Action Buttons, Search)"]
        Table["Data Table<br>(Rows with Action Buttons)"]
        Pagination["Pagination Controls"]
        
        Header --> Table
        Table --> Pagination
        
        subgraph "Dialogs"
            CreateForm["Creation Form"]
            EditForm["Edit Form"]
            DeleteConfirm["Delete Confirmation"]
        end
        
        Header --> |"New Button"| CreateForm
        Table --> |"Edit Button"| EditForm
        Table --> |"Delete Button"| DeleteConfirm
    end
```

Sources:
- [templates/src/pages/inbound/asn.vue:1-50]()
- [templates/src/pages/outbound/dn.vue:1-50]()
- [templates/src/pages/goods/goodslist.vue:1-50]()
- [templates/src/pages/staff/stafflist.vue:1-50]()

### 7.2 Dashboard Components

The dashboard pages use charts and summary cards to display business analytics:

```mermaid
flowchart TB
    subgraph "Dashboard Structure"
        Tabs["Navigation Tabs<br>(Outbound, Inbound, Combined)"]
        
        subgraph "Dashboard Content"
            SummaryCards["Summary Metric Cards"]
            Charts["ECharts Visualizations"]
            Tables["Data Tables"]
        end
        
        Tabs --> |"Tab Selection"| Dashboard Content
    end
```

Sources:
- [templates/src/pages/dashboard/dashboard.vue:1-52]()

## 8. Form Handling and Validation

Forms for data entry and editing use Quasar's form components with built-in validation:

1. **Input Controls** - Text fields, selects, numeric inputs
2. **Validation Rules** - Required fields, numeric constraints, etc.
3. **Submission Handling** - Form submission with API calls
4. **Error Handling** - Display of validation and server errors

Sources:
- [templates/src/pages/inbound/asn.vue:159-520]()
- [templates/src/pages/staff/stafflist.vue:158-212]()

## 9. Development Guidelines

### 9.1 Adding New Components

When adding new components:

1. Create the Vue component file in the appropriate directory under `pages/`
2. Add the route in `routes.js`
3. Add translations for all supported languages
4. Implement the API integration using the axios_request utility functions

### 9.2 Internationalization

When adding new text:

1. Add the translation key to all language files in the `i18n` directory
2. Use the `$t('key')` function in templates
3. Ensure the key hierarchy matches the module structure

### 9.3 Authentication

For protected routes and API calls:

1. Use the authenticated API methods from `axios_request.js`
2. Check the authentication state before performing sensitive operations
3. Handle unauthorized responses appropriately

## 10. Mobile Integration

The frontend is designed to be responsive and also supports mobile usage through Cordova integration. The mobile implementation uses the same codebase with responsive design considerations.

```mermaid
flowchart TB
    subgraph "Mobile Implementation"
        Cordova["Cordova Container"]
        WebView["WebView"]
        
        subgraph "Vue Application"
            ResponsiveUI["Responsive UI Components"]
            MobileSpecific["Mobile-Specific Views"]
            Scanner["Scanner Integration"]
        end
        
        Cordova --> WebView
        WebView --> Vue Application
        MobileSpecific --> Scanner
    end
```

Sources:
- [templates/package.json:12-39]()
- [templates/src/layouts/MainLayout.vue:24-95]()

This documentation provides an overview of the GreaterWMS frontend system. It covers the architecture, key technologies, component structure, authentication, internationalization, and development guidelines. For specific implementation details, please refer to the corresponding source files.

---

