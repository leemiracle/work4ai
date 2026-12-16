<!-- source: DeepWiki mcp.deepwiki.com · repo gitpod-io/gitpod · page 4 Frontend Components · fetched 2026-11-19 -->

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [components/dashboard/src/Analytics.tsx](components/dashboard/src/Analytics.tsx)
- [components/dashboard/src/App.tsx](components/dashboard/src/App.tsx)
- [components/dashboard/src/AppNotifications.tsx](components/dashboard/src/AppNotifications.tsx)
- [components/dashboard/src/Login.tsx](components/dashboard/src/Login.tsx)
- [components/dashboard/src/OnaRightPanel.tsx](components/dashboard/src/OnaRightPanel.tsx)
- [components/dashboard/src/app/AppRoutes.tsx](components/dashboard/src/app/AppRoutes.tsx)
- [components/dashboard/src/components/DateSelector.tsx](components/dashboard/src/components/DateSelector.tsx)
- [components/dashboard/src/components/LinkButton.tsx](components/dashboard/src/components/LinkButton.tsx)
- [components/dashboard/src/components/Loader.tsx](components/dashboard/src/components/Loader.tsx)
- [components/dashboard/src/components/PillLabel.tsx](components/dashboard/src/components/PillLabel.tsx)
- [components/dashboard/src/icons/Spinner.svg](components/dashboard/src/icons/Spinner.svg)
- [components/dashboard/src/icons/gitpod.svg](components/dashboard/src/icons/gitpod.svg)
- [components/dashboard/src/images/ona-application.webp](components/dashboard/src/images/ona-application.webp)
- [components/dashboard/src/images/ona-wordmark.svg](components/dashboard/src/images/ona-wordmark.svg)
- [components/dashboard/src/projects/projects.routes.ts](components/dashboard/src/projects/projects.routes.ts)
- [components/dashboard/src/start/OnaBanner.tsx](components/dashboard/src/start/OnaBanner.tsx)
- [components/dashboard/src/start/StartPage.tsx](components/dashboard/src/start/StartPage.tsx)
- [components/dashboard/src/teams/TeamSettings.tsx](components/dashboard/src/teams/TeamSettings.tsx)
- [components/dashboard/src/workspaces/BlogBanners.tsx](components/dashboard/src/workspaces/BlogBanners.tsx)
- [components/dashboard/src/workspaces/workspaces.routes.ts](components/dashboard/src/workspaces/workspaces.routes.ts)
- [components/server/src/analytics.ts](components/server/src/analytics.ts)

</details>



The Gitpod frontend system provides the client-side interface for the Gitpod development environment platform. It consists of a React-based dashboard application that enables users to manage workspaces, configure settings, collaborate with teams, and interact with the full range of Gitpod features. This document describes the architecture, key components, and interaction patterns of the frontend system.

For information about server-side implementation, see [Server-side Components](#2). For details on workspace management, see [Workspace Management](#3).

## Architecture Overview

The Gitpod frontend is built as a modern single-page application (SPA) using React with TypeScript. It follows a component-based architecture with a clear separation of concerns between UI components, data fetching, and application state management.

```mermaid
flowchart TD
    subgraph "Dashboard Frontend Architecture"
        ReactApp["React Application"]
        Routing["Routing System"]
        Components["UI Components"]
        DataLayer["Data Layer"]
        StateManagement["State Management"]
        
        ReactApp --> Routing
        ReactApp --> Components
        ReactApp --> DataLayer
        ReactApp --> StateManagement
        
        subgraph "Routing"
            Router["BrowserRouter"]
            Routes["AppRoutes"]
            ErrorPages["ErrorPages"]
            
            Router --> Routes
            Router --> ErrorPages
        end
        
        subgraph "UI Components"
            CoreComponents["Core Components"]
            Pages["Feature Pages"]
            Forms["Form Components"]
            
            CoreComponents --> Pages
            CoreComponents --> Forms
        end
        
        subgraph "Data Layer"
            ReactQuery["TanStack Query"]
            APIClients["API Clients"]
            DataQueries["Feature-Specific Queries"]
            
            ReactQuery --> APIClients
            ReactQuery --> DataQueries
        end
        
        subgraph "State Management"
            ContextProviders["Context Providers"]
            Hooks["Custom Hooks"]
            LocalState["Component State"]
            
            ContextProviders --> Hooks
            Hooks --> LocalState
        end
    end

    subgraph "Backend Services"
        ServerAPI["GitpodServerImpl"]
        WorkspaceManager["WorkspaceManager"]
        OrgServices["Organization Services"]
    end
    
    DataLayer <--> ServerAPI
    DataLayer <--> WorkspaceManager
    DataLayer <--> OrgServices
```

Sources: [components/dashboard/src/App.tsx:7-101](components/dashboard/src/App.tsx:7-101), [components/dashboard/src/app/AppRoutes.tsx:7-274](components/dashboard/src/app/AppRoutes.tsx:7-274)

## Core Application Structure

The application is organized into several layers, starting with the initialization and bootstrapping in the main application components, which set up the necessary providers and render the root components.

### Main Application Component

The main `App` component handles authentication flow and data loading before rendering the appropriate UI:

```mermaid
flowchart TB
    subgraph "App Component Flow"
        App["App Component"]
        UserLoader["useUserLoader()"]
        OrgLoader["useCurrentOrg()"]
        Loading["AppLoading"]
        Auth["Authentication Check"]
        AppBlockingFlows["AppBlockingFlows"]
        AppRoutes["AppRoutes"]
        Login["Login Component"]
        
        App --> UserLoader
        App --> OrgLoader
        UserLoader --> Loading
        Loading --> Auth
        
        Auth -->|"User Authenticated"| AppBlockingFlows
        Auth -->|"Not Authenticated"| Login
        
        AppBlockingFlows --> AppRoutes
    end
```

Sources: [components/dashboard/src/App.tsx:25-90](components/dashboard/src/App.tsx:25-90)

### Root Application Router

The `RootAppRouter` component serves as the top-level router that handles error pages and the main application routes:

```mermaid
flowchart TD
    subgraph "Root Router Structure"
        RootRouter["RootAppRouter"]
        Switch["Switch Component"]
        ErrorRoute["Route path='/error'"]
        AppRoute["Route path='*'"]
        
        RootRouter --> Switch
        Switch --> ErrorRoute
        Switch --> AppRoute
        
        ErrorRoute --> ErrorPages["ErrorPages Component"]
        AppRoute --> App["App Component"]
    end
```

Sources: [components/dashboard/src/App.tsx:92-100](components/dashboard/src/App.tsx:92-100)

### Routing System

The application uses React Router for navigation and is structured with nested routes. The `AppRoutes` component defines the main application routes and handles redirects for legacy paths.

```mermaid
flowchart TD
    subgraph "AppRoutes Structure"
        AppRoutes["AppRoutes Component"]
        Switch1["Outer Switch"]
        NewRoute["Route path='/new'"]
        ContainerRoute["Route path='*'"]
        
        AppRoutes --> Switch1
        Switch1 --> NewRoute
        Switch1 --> ContainerRoute
        
        NewRoute --> CreateWorkspacePage["CreateWorkspacePage"]
        
        ContainerRoute --> Container["Container div"]
        Container --> Menu["Menu Component"]
        Container --> AppNotifications["AppNotifications"]
        Container --> Switch2["Inner Switch"]
        
        subgraph "Inner Routes"
            WorkspacesRoute["Route path='/workspaces'"]
            SettingsRoutes["User Settings Routes"]
            AdminRoutes["Admin Routes"]
            TeamRoutes["Team Routes"]
            RepositoriesRoutes["Repositories Routes"]
            PrebuildsRoutes["Prebuilds Routes"]
            RedirectRoutes["Legacy Redirects"]
            
            Switch2 --> WorkspacesRoute
            Switch2 --> SettingsRoutes
            Switch2 --> AdminRoutes
            Switch2 --> TeamRoutes
            Switch2 --> RepositoriesRoutes
            Switch2 --> PrebuildsRoutes
            Switch2 --> RedirectRoutes
        end
    end
```

Sources: [components/dashboard/src/app/AppRoutes.tsx:83-274](components/dashboard/src/app/AppRoutes.tsx:83-274)

## UI Component System

The frontend uses a combination of custom UI components and the PodKit component library to build its interface. Most components are located in the `components/dashboard/src/components` directory, with feature-specific components organized in their respective feature directories.

### Component Hierarchy

```mermaid
flowchart TD
    subgraph "UI Component System"
        BaseComponents["Base Components"]
        FeatureComponents["Feature Components"]
        Pages["Page Components"]
        
        BaseComponents --> FeatureComponents
        FeatureComponents --> Pages
        BaseComponents --> Pages
        
        subgraph "Base Components"
            PodkitComponents["PodKit Components\n(@podkit/*)"]
            Buttons["Buttons\n(Button, LinkButton)"]
            Forms["Form Elements\n(InputField, TextInputField, Switch)"]
            Layout["Layout Components\n(Menu, AppNotifications)"]
            Feedback["Feedback Components\n(Alert, Toast, Modal)"]
            Typography["Typography\n(Heading1, Heading2, Subheading)"]
        end
        
        subgraph "Feature Components"
            WorkspaceComponents["Workspace Components"]
            TeamComponents["Team Components"]
            UserComponents["User Components"]
            LoginComponents["Login Components"]
            NotificationComponents["Notification Components"]
        end
        
        subgraph "Pages"
            CreateWorkspace["CreateWorkspacePage"]
            StartWorkspace["StartWorkspace"] 
            TeamSettings["TeamSettings"]
            Login["Login"]
            AppRoutes["AppRoutes"]
        end
    end
```

Sources: [components/dashboard/src/components/PillLabel.tsx:1-34](components/dashboard/src/components/PillLabel.tsx:1-34), [components/dashboard/src/components/LinkButton.tsx:1-47](components/dashboard/src/components/LinkButton.tsx:1-47), [components/dashboard/src/teams/TeamSettings.tsx:11-478](components/dashboard/src/teams/TeamSettings.tsx:11-478), [components/dashboard/src/Login.tsx:7-494](components/dashboard/src/Login.tsx:7-494)

### Key UI Patterns

The UI follows these consistent patterns:

1. **Component-based architecture**: Each feature is composed of smaller, reusable components
2. **Composition over inheritance**: Components are composed together rather than extended
3. **Controlled components**: Form inputs are controlled via React state
4. **Responsive design**: UI adapts to different screen sizes using Tailwind CSS classes
5. **Context-based theming**: Dark/light mode support via ThemeContext
6. **PodKit integration**: Leveraging the PodKit component library for consistent UI elements

Sources: [components/dashboard/src/App.tsx:31-48](components/dashboard/src/App.tsx:31-48), [components/dashboard/src/components/PillLabel.tsx:8-16](components/dashboard/src/components/PillLabel.tsx:8-16), [components/dashboard/src/Login.tsx:132-148](components/dashboard/src/Login.tsx:132-148)

## State Management and Data Fetching

Gitpod's frontend uses a combination of approaches for state management:

### State Management Architecture

```mermaid
flowchart TD
    subgraph "State Management"
        GlobalState["Global Application State"]
        FeatureState["Feature-Specific State"]
        ComponentState["Component-Local State"]
        
        GlobalState --> FeatureState
        FeatureState --> ComponentState
        
        subgraph "Global State"
            UserContext["UserContext\n(Authentication & User Data)"]
            ThemeContext["ThemeContext\n(UI Theme Settings)"]
            ToastContext["ToastContext\n(Notification System)"]
        end
        
        subgraph "Feature State"
            OrgQueries["Organization Queries\n(useCurrentOrg)"]
            WorkspaceQueries["Workspace Queries"]
            SettingsQueries["Settings Queries\n(useOrgSettingsQuery)"]
            FFQueries["Feature Flag Queries\n(useFeatureFlag)"]
            BillingQueries["Billing Queries\n(useOrgBillingMode)"]
        end
        
        subgraph "Data Fetching"
            TanStackQuery["TanStack Query"]
            APIClients["API Clients\n(userClient, organizationClient)"]
            CustomHooks["Custom Query Hooks"]
            
            TanStackQuery --> APIClients
            TanStackQuery --> CustomHooks
        end
    end
```

Sources: [components/dashboard/src/App.tsx:10-31](components/dashboard/src/App.tsx:10-31), [components/dashboard/src/AppNotifications.tsx:7-22](components/dashboard/src/AppNotifications.tsx:7-22), [components/dashboard/src/teams/TeamSettings.tsx:28-31](components/dashboard/src/teams/TeamSettings.tsx:28-31)

### Key Context Providers and Hooks

- **UserContext**: Manages user authentication state and profile information
- **ThemeContext**: Handles light/dark theme preference with `isDark` and `setIsDark` values
- **ToastContext**: Provides toast notification functionality
- **useCurrentOrg**: Hook to access the current organization data
- **useFeatureFlag**: Hook to check if a feature flag is enabled

### Data Fetching Patterns

The application uses TanStack Query (React Query) for data fetching, with custom hooks for specific data requirements:

```mermaid
flowchart LR
    subgraph "Data Fetching Pattern"
        Component["React Component"]
        QueryHook["Custom Query Hook\n(e.g., useCurrentOrg)"]
        ReactQuery["TanStack Query\n(useQuery)"]
        APIClient["API Client\n(e.g., organizationClient)"]
        Backend["Backend API"]
        
        Component -->|"Calls"| QueryHook
        QueryHook -->|"Uses"| ReactQuery
        ReactQuery -->|"Calls"| APIClient
        APIClient -->|"Requests"| Backend
        Backend -->|"Responds"| APIClient
        APIClient -->|"Returns"| ReactQuery
        ReactQuery -->|"Caches & Returns"| QueryHook
        QueryHook -->|"Returns data, isLoading, error"| Component
    end
```

Sources: [components/dashboard/src/data/organizations/orgs-query.ts](components/dashboard/src/data/organizations/orgs-query.ts), [components/dashboard/src/service/public-api.ts](components/dashboard/src/service/public-api.ts)

## Key Frontend Features

The frontend implements several key features, each with its own set of components and state management.

### Authentication and Login Flow

The login flow is a critical part of the application, handling user authentication and redirects:

```mermaid
flowchart TB
    subgraph "Login Flow"
        Login["Login Component"]
        LoginContent["LoginContent"]
        AuthProviders["Auth Provider Buttons"]
        SSOLogin["SSOLoginForm"]
        OpenLogin["openLogin() Function"]
        AuthorizeWindow["openAuthorizeWindow()"]
        UpdateUser["updateUser() Function"]
        
        Login --> LoginContent
        LoginContent --> AuthProviders
        LoginContent --> SSOLogin
        
        AuthProviders -->|"Click"| OpenLogin
        SSOLogin -->|"Submit"| AuthorizeWindow
        
        AuthorizeWindow -->|"Success"| UpdateUser
        UpdateUser -->|"Set User"| Redirect["Redirect to Dashboard"]
    end
```

Sources: [components/dashboard/src/Login.tsx:65-126](components/dashboard/src/Login.tsx:65-126), [components/dashboard/src/Login.tsx:210-251](components/dashboard/src/Login.tsx:210-251)

### Workspace Management

The workspace creation and management flow is one of the most important features:

```mermaid
flowchart TB
    subgraph "Workspace Creation and Starting Flow"
        CreateWS["CreateWorkspacePage"]
        AppRoutes["AppRoutes Component"]
        StartWS["StartWorkspace Component"]
        StartPage["StartPage Component"]
        
        AppRoutes -->|"Route /new"| CreateWS
        AppRoutes -->|"Route /start"| StartWS
        
        subgraph "StartWorkspace Flow"
            StartWS --> StartPage
            StartPage -->|"Phase: Checking"| Checking["Checking Phase"]
            StartPage -->|"Phase: Preparing"| Preparing["Preparing Phase"]
            StartPage -->|"Phase: Creating"| Creating["Creating Phase"]
            StartPage -->|"Phase: Starting"| Starting["Starting Phase"]
            StartPage -->|"Phase: Running"| Running["Running Phase"]
            StartPage -->|"Phase: IdeReady"| IdeReady["IDE Ready Phase"]
            
            IdeReady -->|"Redirect"| IDE["IDE Interface"]
        end
    end
```

Sources: [components/dashboard/src/app/AppRoutes.tsx:122-122](components/dashboard/src/app/AppRoutes.tsx:122-122), [components/dashboard/src/start/StartPage.tsx:21-97](components/dashboard/src/start/StartPage.tsx:21-97)

### Team and Organization Settings

The team settings page allows organization owners to configure various aspects of their organization:

```mermaid
flowchart TD
    subgraph "Team Settings"
        TeamSettings["TeamSettings Component"]
        OrgSettingsPage["OrgSettingsPage"]
        
        TeamSettings --> OrgSettingsPage
        
        subgraph "Settings Sections"
            GeneralSection["General Settings"]
            DefaultRoleSection["Default Role Settings"]
            WorkspaceImagesSection["Workspace Images Settings"]
            DockerRegistrySection["Docker Registry Authentication"]
            InsightsSection["Insights Settings"]
            DeleteOrgSection["Delete Organization"]
            
            OrgSettingsPage --> GeneralSection
            OrgSettingsPage --> DefaultRoleSection
            OrgSettingsPage --> WorkspaceImagesSection
            OrgSettingsPage --> DockerRegistrySection
            OrgSettingsPage --> InsightsSection
            OrgSettingsPage --> DeleteOrgSection
        end
        
        subgraph "Data Management"
            UpdateOrgMutation["useUpdateOrgMutation"]
            UpdateSettingsMutation["useUpdateOrgSettingsMutation"]
            OrgSettingsQuery["useOrgSettingsQuery"]
            
            GeneralSection --> UpdateOrgMutation
            DefaultRoleSection --> UpdateSettingsMutation
            WorkspaceImagesSection --> UpdateSettingsMutation
            InsightsSection --> UpdateSettingsMutation
        end
    end
```

Sources: [components/dashboard/src/teams/TeamSettings.tsx:41-334](components/dashboard/src/teams/TeamSettings.tsx:41-334)

## Notifications and Alerts System

The application includes a comprehensive notification system to inform users about important updates, warnings, and system status.

```mermaid
flowchart TD
    subgraph "Notification System"
        AppNotifications["AppNotifications Component"]
        TopNotification["topNotification State"]
        NotificationTypes["Notification Types"]
        Alert["Alert Component"]
        Toast["Toast Component"]
        
        AppNotifications --> TopNotification
        TopNotification --> Alert
        
        subgraph "Notification Types"
            PrivacyPolicy["UPDATED_PRIVACY_POLICY"]
            GitpodFlex["GITPOD_FLEX_INTRODUCTION"]
            InvalidBilling["INVALID_BILLING_ADDRESS"]
            GitpodClassic["GITPOD_CLASSIC_SUNSET"]
            MaintenanceBanner["MaintenanceModeBanner"]
            MaintenanceNotification["MaintenanceNotificationBanner"]
        end
        
        subgraph "Notification Storage"
            LocalStorage["localStorage"]
            DismissedNotifications["KEY_APP_DISMISSED_NOTIFICATIONS"]
            
            AppNotifications -->|"Read/Write"| LocalStorage
            LocalStorage -->|"Store"| DismissedNotifications
        end
    end
```

Sources: [components/dashboard/src/AppNotifications.tsx:164-281](components/dashboard/src/AppNotifications.tsx:164-281), [components/dashboard/src/components/toasts/Toasts.tsx](components/dashboard/src/components/toasts/Toasts.tsx)

## Analytics and Tracking

The frontend includes analytics tracking to monitor user interactions and feature usage:

```mermaid
flowchart TD
    subgraph "Analytics System"
        TrackEvent["trackEvent() Function"]
        TrackButtonOrAnchor["trackButtonOrAnchor() Function"]
        TrackPathChange["trackPathChange() Function"]
        TrackLocation["trackLocation() Function"]
        SendTrackEvent["sendTrackEvent() Function"]
        SendAnalytics["sendAnalytics() Function"]
        
        TrackEvent --> SendTrackEvent
        TrackButtonOrAnchor --> SendTrackEvent
        TrackPathChange --> SendTrackEvent
        TrackLocation --> SendAnalytics
        SendTrackEvent --> SendAnalytics
        
        SendAnalytics -->|"POST Request"| AnalyticsEndpoint["/_analytics/ Endpoint"]
        
        subgraph "Event Types"
            InviteUrl["invite_url_requested"]
            OrgAuth["organisation_authorised"]
            Feedback["feedback_submitted"]
            PolicyUpdate["privacy_policy_update_accepted"]
            CoachmarkDismissed["coachmark_dismissed"]
            ModalDismiss["modal_dismiss"]
            IDEConfig["ide_configuration_changed"]
            StatusRendered["status_rendered"]
            ErrorRendered["error_rendered"]
            VideoClicked["video_clicked"]
            WaitlistJoined["waitlist_joined"]
        end
    end
```

Sources: [components/dashboard/src/Analytics.tsx:142-301](components/dashboard/src/Analytics.tsx:142-301), [components/server/src/analytics.ts:14-165](components/server/src/analytics.ts:14-165)

## Integration with Backend Services

The frontend communicates with backend services through a combination of API clients and WebSocket connections.

```mermaid
flowchart LR
    subgraph "Frontend"
        APIClients["API Clients"]
        Mutations["Mutation Hooks"]
        Queries["Query Hooks"]
        WSListeners["WebSocket Listeners"]
    end
    
    subgraph "Backend Services"
        GitpodServer["GitpodServerImpl"]
        WorkspaceManager["WorkspaceManager"]
        PublicAPI["Public API"]
        AuthService["Auth Service"]
    end
    
    APIClients --> GitpodServer
    APIClients --> PublicAPI
    Mutations --> GitpodServer
    Mutations --> PublicAPI
    Queries --> GitpodServer
    Queries --> PublicAPI
    WSListeners <--> GitpodServer
    WSListeners <--> WorkspaceManager
```

Sources: [components/dashboard/src/service/service.ts](components/dashboard/src/service/service.ts), [components/dashboard/src/service/public-api.ts](components/dashboard/src/service/public-api.ts)

## Styling and Theming

The application uses a combination of Tailwind CSS for utility-based styling and supports light and dark themes through a theme context.

```mermaid
flowchart TD
    subgraph "Styling System"
        ThemeContext["ThemeContext"]
        TailwindCSS["Tailwind CSS"]
        ComponentStyles["Component-specific Styles"]
        
        ThemeContext -->|"isDark: true/false"| TailwindCSS
        TailwindCSS --> ComponentStyles
        
        subgraph "Theme Toggle"
            ThemeToggle["Theme Toggle (Ctrl+⌘+Shift+M)"]
            ThemeContext <-->|"setIsDark()"| ThemeToggle
        end
    end
```

Sources: [components/dashboard/src/App.tsx:31-48](components/dashboard/src/App.tsx:31-48), [components/dashboard/package.json:61-69](components/dashboard/package.json:61-69)

## Feature Flags

The application uses feature flags to enable or disable features based on various conditions:

```typescript
const featureFlags = {
    oidcServiceEnabled: false,
    orgGitAuthProviders: true,
    userGitAuthProviders: false,
    gitpod_desktop_use_local_ssh_proxy: false,
    enabledOrbitalDiscoveries: "",
    dataops: false,
    enable_multi_org: false,
    showBrowserExtensionPromotion: false,
    enable_experimental_jbtb: false,
    enabled_configuration_prebuild_full_clone: false,
    enterprise_onboarding_enabled: false,
    commit_annotation_setting_enabled: false,
};
```

Feature flags are accessed via a custom hook:

```typescript
export const useFeatureFlag = <K extends keyof FeatureFlags>(featureFlag: K): FeatureFlags[K] | boolean => {
    // Implementation fetches flag values based on user and organization context
};
```

Sources: [components/dashboard/src/data/featureflag-query.ts:13-57](components/dashboard/src/data/featureflag-query.ts:13-57)

## Conclusion

The Gitpod frontend is a comprehensive React application that provides a user-friendly interface for managing workspaces, organizations, and user settings. It follows modern React patterns and best practices, with a clear separation of concerns between UI components, data fetching, and state management. The component-based architecture allows for reusability and maintainability, while the use of TanStack Query simplifies data fetching and caching.

The frontend integrates seamlessly with the backend services through a combination of API clients and WebSocket connections, providing real-time updates and a responsive user experience. The system is also designed to be extensible through feature flags, allowing for easy addition or removal of features.

---

