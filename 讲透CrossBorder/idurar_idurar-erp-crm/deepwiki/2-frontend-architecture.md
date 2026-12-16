<!-- source: DeepWiki mcp.deepwiki.com · repo idurar/idurar-erp-crm · page 2 Frontend Architecture · fetched 2026-11-17 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/authUser.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/forgetPassword.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/login.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js)
- [backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js](backend/src/controllers/middlewaresControllers/createAuthMiddleware/resetPassword.js)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/index.html](frontend/index.html)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/ErpApp.jsx](frontend/src/apps/ErpApp.jsx)
- [frontend/src/apps/Header/HeaderContainer.jsx](frontend/src/apps/Header/HeaderContainer.jsx)
- [frontend/src/apps/Header/UpgradeButton.jsx](frontend/src/apps/Header/UpgradeButton.jsx)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/apps/Navigation/NavigationContainer.jsx](frontend/src/apps/Navigation/NavigationContainer.jsx)
- [frontend/src/components/PageLoader/index.jsx](frontend/src/components/PageLoader/index.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/forms/ForgetPasswordForm.jsx](frontend/src/forms/ForgetPasswordForm.jsx)
- [frontend/src/forms/LoginForm.jsx](frontend/src/forms/LoginForm.jsx)
- [frontend/src/forms/RegisterForm.jsx](frontend/src/forms/RegisterForm.jsx)
- [frontend/src/layout/AuthLayout/index.jsx](frontend/src/layout/AuthLayout/index.jsx)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [frontend/src/modules/AuthModule/SideContent.jsx](frontend/src/modules/AuthModule/SideContent.jsx)
- [frontend/src/modules/AuthModule/index.jsx](frontend/src/modules/AuthModule/index.jsx)
- [frontend/src/pages/About.jsx](frontend/src/pages/About.jsx)
- [frontend/src/style/partials/auth.css](frontend/src/style/partials/auth.css)
- [frontend/src/style/partials/customAntd.css](frontend/src/style/partials/customAntd.css)
- [frontend/src/style/partials/navigation.css](frontend/src/style/partials/navigation.css)
- [image.png](image.png)

</details>



This page documents the frontend architecture of the IDURAR ERP/CRM system. It covers the structure, organization, key components, and design patterns used in the frontend codebase. For information about the backend architecture, see [Backend Architecture](#3).

## Overview

The IDURAR frontend is built as a single-page application (SPA) using React.js with a component-based architecture. It leverages Redux for state management, React Router for navigation, Ant Design for UI components, and supports internationalization through a custom implementation.

### Technology Stack

| Technology | Purpose |
|------------|---------|
| React.js | UI library for building component-based interfaces |
| Redux/Redux Toolkit | State management |
| React Router | Navigation and routing |
| Ant Design | UI component library |
| Vite | Build tool and development server |
| Axios | HTTP client for API communication |

Sources: [frontend/package.json:9-28](), [frontend/index.html:12-16]()

## Application Structure

### Entry Points and Root Components

The application entry begins with `main.jsx`, which renders the root `IdurarOs` component. This component serves as the application's foundation, determining whether to render the authenticated application (`ErpApp`) or authentication routes (`AuthRouter`).

```mermaid
flowchart TD
    subgraph "Entry Flow"
        main["main.jsx"]
        IdurarOs["IdurarOs.jsx"]
        ErpApp["ErpApp.jsx"]
        AuthRouter["AuthRouter.jsx"]
        
        main --> IdurarOs
        IdurarOs -- "isLoggedIn" --> ErpApp
        IdurarOs -- "!isLoggedIn" --> AuthRouter
    end
    
    subgraph "Auth Pages"
        Login["Login Page"]
        Register["Register Page"]
        ForgetPassword["ForgetPassword Page"]
        ResetPassword["ResetPassword Page"]
        
        AuthRouter --> Login
        AuthRouter --> Register
        AuthRouter --> ForgetPassword
        AuthRouter --> ResetPassword
    end
    
    subgraph "Main Application"
        AppRouter["AppRouter.jsx"]
        Dashboard["Dashboard"]
        Invoice["Invoice"]
        Payment["Payment"]
        Customer["Customer"]
        Settings["Settings"]
        
        ErpApp --> AppRouter
        AppRouter --> Dashboard
        AppRouter --> Invoice
        AppRouter --> Payment
        AppRouter --> Customer
        AppRouter --> Settings
    end
```

Sources: [frontend/src/apps/IdurarOs.jsx:23-73](), [frontend/src/apps/ErpApp.jsx:25-90](), [frontend/index.html:15-16]()

### Main Layout Structure

The authenticated application uses a layout with three main sections:

1. **Navigation sidebar** - Contains the application menu
2. **Header** - Contains user profile information and actions
3. **Content area** - Renders the current route from `AppRouter`

```mermaid
flowchart TD
    subgraph "Layout Structure"
        ErpLayout["ErpApp Layout"]
        Navigation["Navigation Component"]
        Header["HeaderContent Component"]
        Content["Content Area"]
        AppRouter["AppRouter Component"]
        
        ErpLayout --> Navigation
        ErpLayout --> Header
        ErpLayout --> Content
        Content --> AppRouter
    end
    
    subgraph "Navigation"
        NavMenu["Navigation Menu"]
        NavItem1["Dashboard Item"]
        NavItem2["Invoice Item"]
        NavItem3["Payment Item"]
        NavItem4["Customer Item"]
        NavItem5["Settings Item"]
        
        NavMenu --> NavItem1
        NavMenu --> NavItem2
        NavMenu --> NavItem3
        NavMenu --> NavItem4
        NavMenu --> NavItem5
    end
    
    subgraph "Header"
        ProfileDropdown["Profile Dropdown"]
        UpgradeButton["Upgrade Button"]
        
        Header --> ProfileDropdown
        Header --> UpgradeButton
    end
```

Sources: [frontend/src/apps/ErpApp.jsx:52-89](), [frontend/src/apps/Navigation/NavigationContainer.jsx:31-213](), [frontend/src/apps/Header/HeaderContainer.jsx:17-129]()

## Component Organization

The frontend codebase organizes components into several directories based on their purpose and scope:

```mermaid
graph TD
    subgraph "Frontend Directory Structure"
        apps["apps/"]
        modules["modules/"]
        components["components/"]
        forms["forms/"]
        router["router/"]
        redux["redux/"]
        locale["locale/"]
        style["style/"]
    end
    
    apps --> |"Root components"| RootComponents["IdurarOs.jsx\nErpApp.jsx"]
    apps --> |"Layout components"| LayoutComponents["Navigation/\nHeader/"]
    
    modules --> |"Feature modules"| FeatureModules["AuthModule/\nOther modules"]
    
    components --> |"Reusable components"| ReusableComponents["PageLoader/\nOther components"]
    
    forms --> |"Form components"| FormComponents["LoginForm.jsx\nRegisterForm.jsx\nForgetPasswordForm.jsx"]
    
    router --> |"Routing components"| RoutingComponents["AppRouter.jsx\nAuthRouter.jsx"]
    
    redux --> |"State management"| StateManagement["auth/\nsettings/\nOther slices"]
    
    locale --> |"Internationalization"| I18n["useLanguage.jsx\nLocalization.jsx"]
    
    style --> |"Styling"| Styling["partials/\nimages/"]
```

Sources: [frontend/src/apps/IdurarOs.jsx:1-73](), [frontend/src/apps/ErpApp.jsx:1-90](), [frontend/src/modules/AuthModule/index.jsx:1-46](), [frontend/src/components/PageLoader/index.jsx:1-14](), [frontend/src/forms/LoginForm.jsx:1-56](), [frontend/src/forms/RegisterForm.jsx:1-112]()

## Authentication System

The authentication system handles user login, registration, password recovery, and session management. It uses the following components:

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant AuthPage as "Auth Page"
    participant AuthForm as "Auth Form"
    participant Redux as "Redux Store"
    participant API as "Backend API"

    User->>AuthPage: Access login/register page
    AuthPage->>AuthForm: Render form
    User->>AuthForm: Fill credentials
    AuthForm->>Redux: Dispatch auth action
    Redux->>API: Send auth request
    API->>Redux: Return JWT token
    Redux->>Redux: Store auth state
    Redux->>User: Redirect to main app
```

### Authentication Components

The authentication system uses a modular approach with components for different authentication actions:

- `AuthModule` - Base component for all auth pages
- `LoginForm` - Form for user login
- `RegisterForm` - Form for user registration
- `ForgetPasswordForm` - Form for password recovery
- `AuthLayout` - Layout for auth pages with side content

Sources: [frontend/src/modules/AuthModule/index.jsx:1-46](), [frontend/src/forms/LoginForm.jsx:1-56](), [frontend/src/forms/RegisterForm.jsx:1-112](), [frontend/src/forms/ForgetPasswordForm.jsx:1-30](), [frontend/src/layout/AuthLayout/index.jsx:1-34]()

## State Management

The application uses Redux for state management, with Redux Toolkit to simplify store configuration and state updates.

### Redux Store Structure

```mermaid
flowchart TD
    subgraph "Redux Store"
        AuthState["Auth State"]
        SettingsState["Settings State"]
        CRUDState["CRUD State"]
        AppState["App State"]
    end
    
    subgraph "Actions"
        AuthActions["Auth Actions"]
        SettingsActions["Settings Actions"]
        CRUDActions["CRUD Actions"]
        AppActions["App Actions"]
    end
    
    subgraph "Selectors"
        AuthSelectors["Auth Selectors"]
        SettingsSelectors["Settings Selectors"]
        CRUDSelectors["CRUD Selectors"]
        AppSelectors["App Selectors"]
    end
    
    subgraph "Components"
        AuthComponents["Auth Components"]
        SettingsComponents["Settings Components"]
        CRUDComponents["CRUD Components"]
        AppComponents["App Components"]
    end
    
    AuthActions --> AuthState
    SettingsActions --> SettingsState
    CRUDActions --> CRUDState
    AppActions --> AppState
    
    AuthState --> AuthSelectors
    SettingsState --> SettingsSelectors
    CRUDState --> CRUDSelectors
    AppState --> AppSelectors
    
    AuthSelectors --> AuthComponents
    SettingsSelectors --> SettingsComponents
    CRUDSelectors --> CRUDComponents
    AppSelectors --> AppComponents
    
    AuthComponents --> AuthActions
    SettingsComponents --> SettingsActions
    CRUDComponents --> CRUDActions
    AppComponents --> AppActions
```

Key state slices include:

1. **Auth State** - Manages authentication status, user information, and permissions
2. **Settings State** - Manages application settings and preferences
3. **CRUD State** - Manages data for CRUD operations (create, read, update, delete)
4. **App State** - Manages general application state like navigation state

Sources: [frontend/src/apps/IdurarOs.jsx:4-4](), [frontend/src/apps/ErpApp.jsx:3-17](), [frontend/src/apps/Header/HeaderContainer.jsx:1-9]()

## Routing System

The application uses React Router for navigation, with separate routers for authenticated and non-authenticated routes.

### Routing Structure

```mermaid
flowchart TD
    subgraph "Routing System"
        AppRouter["AppRouter.jsx"]
        AuthRouter["AuthRouter.jsx"]
        PrivateRoute["PrivateRoute Component"]
        PublicRoute["PublicRoute Component"]
    end
    
    subgraph "Auth Routes"
        Login["Login Route"]
        Register["Register Route"]
        ForgetPassword["ForgetPassword Route"]
        ResetPassword["ResetPassword Route"]
    end
    
    subgraph "Main Routes"
        Dashboard["Dashboard Route"]
        Invoice["Invoice Routes"]
        Payment["Payment Routes"]
        Customer["Customer Routes"]
        Settings["Settings Routes"]
    end
    
    AuthRouter --> PublicRoute
    PublicRoute --> Login
    PublicRoute --> Register
    PublicRoute --> ForgetPassword
    PublicRoute --> ResetPassword
    
    AppRouter --> PrivateRoute
    PrivateRoute --> Dashboard
    PrivateRoute --> Invoice
    PrivateRoute --> Payment
    PrivateRoute --> Customer
    PrivateRoute --> Settings
```

The routing system ensures that:
- Authenticated users can only access protected routes
- Non-authenticated users are redirected to login
- Authenticated users attempting to access auth pages are redirected to the main application

Sources: [frontend/src/apps/IdurarOs.jsx:8-8](), [frontend/src/apps/ErpApp.jsx:19-19]()

## Internationalization (i18n)

The application supports multiple languages through a custom internationalization implementation:

### i18n System Components

1. **Localization** - Wrapper component that provides language context
2. **useLanguage** - Hook for accessing translations
3. **Translation files** - JSON files containing translations for each supported language

```mermaid
flowchart TD
    subgraph "Internationalization System"
        Localization["Localization Component"]
        useLanguage["useLanguage Hook"]
        TranslationFiles["Translation Files"]
    end
    
    subgraph "Application Components"
        Components["React Components"]
    end
    
    TranslationFiles --> Localization
    Localization --> useLanguage
    useLanguage --> Components
    
    subgraph "Languages"
        EN["English"]
        FR["French"]
        ES["Spanish"]
        DE["German"]
        OtherLangs["Other Languages..."]
    end
    
    Localization --> EN
    Localization --> FR
    Localization --> ES
    Localization --> DE
    Localization --> OtherLangs
```

The internationalization system is used throughout the application, with most user-facing text being run through the `translate` function from the `useLanguage` hook.

Sources: [frontend/src/apps/IdurarOs.jsx:8-8](), [frontend/src/apps/Header/HeaderContainer.jsx:13-13](), [frontend/src/apps/Header/UpgradeButton.jsx:7-10](), [frontend/src/apps/Navigation/NavigationContainer.jsx:7-7](), [frontend/src/forms/LoginForm.jsx:5-5]()

## UI Framework and Styling

### Ant Design Integration

The application uses Ant Design (AntD) as its primary UI component library. Key components include:

- **Layout components**: `Layout`, `Content`, `Sider`, `Header`
- **Navigation components**: `Menu`, `Dropdown`
- **Form components**: `Form`, `Input`, `Button`
- **Data display components**: `Table`, `List`

### Custom Styling

In addition to Ant Design styles, the application includes custom CSS files:

- **Global styles**: Basic styling for the entire application
- **Component-specific styles**: Styling for specific components like Navigation, Header
- **Layout styles**: Styling for layout components
- **Auth styles**: Styling for authentication pages

```mermaid
flowchart TD
    subgraph "Styling System"
        AntDesign["Ant Design"]
        CustomCSS["Custom CSS"]
    end
    
    subgraph "Custom CSS Files"
        GlobalCSS["Global CSS"]
        NavigationCSS["Navigation CSS"]
        AuthCSS["Auth CSS"]
        CustomAntD["Customized AntD"]
    end
    
    subgraph "Components"
        UIComponents["UI Components"]
    end
    
    AntDesign --> UIComponents
    CustomCSS --> UIComponents
    
    CustomCSS --> GlobalCSS
    CustomCSS --> NavigationCSS
    CustomCSS --> AuthCSS
    CustomCSS --> CustomAntD
```

Sources: [frontend/src/style/partials/customAntd.css:1-93](), [frontend/src/style/partials/navigation.css:1-65](), [frontend/src/style/partials/auth.css:1-41]()

## API Communication

The frontend communicates with the backend API through a centralized request handler. The communication follows this pattern:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Action as "Redux Action"
    participant APIClient as "API Client"
    participant Backend as "Backend API"
    
    Component->>Action: Dispatch action
    Action->>APIClient: Make API request
    APIClient->>Backend: HTTP request
    Backend->>APIClient: HTTP response
    APIClient->>Action: Process response
    Action->>Component: Update state
```

### Authentication and API Security

API requests include authentication information through:

1. **JWT Token**: Included in the Authorization header for authenticated requests
2. **Error Handling**: Centralized error handling for API responses, including authentication errors
3. **Session Management**: Automatic logout on authentication failure

Sources: [backend/src/controllers/middlewaresControllers/createAuthMiddleware/isValidAuthToken.js:1-71](), [backend/src/controllers/middlewaresControllers/createAuthMiddleware/logout.js:1-36]()

## Responsive Design

The application is designed to work on both desktop and mobile devices:

```mermaid
flowchart TD
    subgraph "Responsive Design"
        Responsive["useResponsive Hook"]
        LayoutSwitch["Layout Switching"]
        SidebarCollapse["Sidebar Collapsing"]
        MobileMenu["Mobile Menu"]
    end
    
    Responsive --> LayoutSwitch
    Responsive --> SidebarCollapse
    Responsive --> MobileMenu
    
    subgraph "Device Types"
        Desktop["Desktop Layout"]
        Tablet["Tablet Layout"]
        Mobile["Mobile Layout"]
    end
    
    LayoutSwitch --> Desktop
    LayoutSwitch --> Mobile
    
    SidebarCollapse --> Desktop
    SidebarCollapse --> Tablet
    
    MobileMenu --> Mobile
```

The responsive design features include:

1. **Adaptive Layout**: Different layouts for desktop and mobile devices
2. **Collapsible Sidebar**: Navigation can be collapsed on smaller screens
3. **Mobile Navigation**: Drawer-based navigation for mobile devices

Sources: [frontend/src/apps/Navigation/NavigationContainer.jsx:33-36](), [frontend/src/apps/ErpApp.jsx:32-32](), [frontend/src/apps/ErpApp.jsx:56-86]()

## Performance Considerations

The application implements several performance optimizations:

1. **Lazy Loading**: Core components are lazy-loaded to reduce initial bundle size
2. **Code Splitting**: Application is split into smaller chunks that load as needed
3. **Suspense**: React Suspense is used for loading states during code splitting

```mermaid
flowchart TD
    subgraph "Performance Optimizations"
        LazyLoading["Lazy Loading"]
        CodeSplitting["Code Splitting"]
        Suspense["React Suspense"]
        Memoization["Component Memoization"]
    end
    
    subgraph "Loading States"
        PageLoader["PageLoader Component"]
    end
    
    LazyLoading --> CodeSplitting
    CodeSplitting --> Suspense
    Suspense --> PageLoader
```

Sources: [frontend/src/apps/IdurarOs.jsx:1-1](), [frontend/src/apps/IdurarOs.jsx:11-16](), [frontend/src/components/PageLoader/index.jsx:1-14]()

## Conclusion

The frontend architecture of the IDURAR ERP/CRM system follows modern React development practices with a component-based structure, centralized state management, and modular organization. The use of Ant Design provides a consistent UI experience, while the custom routing and authentication systems ensure secure access to application features.

The architecture is designed to be maintainable, scalable, and performant, with clear separation of concerns between different parts of the application.

---

