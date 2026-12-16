<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/Open-Assistant · page 2 Web Frontend · fetched 2026-11-19 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/.env](website/.env)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/public/images/logos/redmond_logo.jpg](website/public/images/logos/redmond_logo.jpg)
- [website/public/locales/en/common.json](website/public/locales/en/common.json)
- [website/src/components/Chat/InferencePoweredBy.tsx](website/src/components/Chat/InferencePoweredBy.tsx)
- [website/src/components/CloudflareCaptcha.tsx](website/src/components/CloudflareCaptcha.tsx)
- [website/src/components/Dashboard/SlimFooter.tsx](website/src/components/Dashboard/SlimFooter.tsx)
- [website/src/components/Footer.tsx](website/src/components/Footer.tsx)
- [website/src/components/Header/Header.tsx](website/src/components/Header/Header.tsx)
- [website/src/components/Header/UserMenu.tsx](website/src/components/Header/UserMenu.tsx)
- [website/src/components/Layout.tsx](website/src/components/Layout.tsx)
- [website/src/components/SideMenu.tsx](website/src/components/SideMenu.tsx)
- [website/src/components/SideMenuLayout.tsx](website/src/components/SideMenuLayout.tsx)
- [website/src/components/TeamMember.tsx](website/src/components/TeamMember.tsx)
- [website/src/components/UserDisplayNameCell.tsx](website/src/components/UserDisplayNameCell.tsx)
- [website/src/data/team.json](website/src/data/team.json)
- [website/src/lib/captcha.ts](website/src/lib/captcha.ts)
- [website/src/middleware.ts](website/src/middleware.ts)
- [website/src/pages/_app.tsx](website/src/pages/_app.tsx)
- [website/src/pages/api/auth/[...nextauth].ts](website/src/pages/api/auth/[...nextauth].ts)
- [website/src/pages/auth/signin.tsx](website/src/pages/auth/signin.tsx)
- [website/src/pages/chat/[id].tsx](website/src/pages/chat/[id].tsx)
- [website/src/pages/contributors.tsx](website/src/pages/contributors.tsx)
- [website/src/pages/dashboard.tsx](website/src/pages/dashboard.tsx)
- [website/src/pages/index.tsx](website/src/pages/index.tsx)
- [website/src/pages/team.tsx](website/src/pages/team.tsx)
- [website/src/styles/Theme/index.ts](website/src/styles/Theme/index.ts)
- [website/src/types/Providers.ts](website/src/types/Providers.ts)

</details>



The Web Frontend is the user-facing part of Open Assistant, providing interfaces for users to interact with the assistant, contribute training data through tasks, and manage their accounts. It's built using Next.js, React, and Chakra UI, with additional libraries for authentication, data fetching, and internationalization.

For information about the backend services that the frontend communicates with, see the [Backend API](#3) and [Inference System](#4) documentation pages.

## Architecture Overview

The Web Frontend is a Next.js application that communicates with two main backend services: the Backend API for user management, tasks, and message data, and the Inference API for chat functionality with the assistant.

```mermaid
graph TD
    subgraph "Web Frontend"
        NextApp["Next.js Application"] --> Pages["Pages"]
        NextApp --> Components["Components"]
        NextApp --> LayoutSystem["Layout System"]
        NextApp --> NextAuth["Authentication (NextAuth)"]
        NextApp --> APIClients["API Clients"]
        
        Pages --> Landing["/"]
        Pages --> Dashboard["/dashboard"]
        Pages --> Chat["/chat"]
        Pages --> Auth["/auth/*"]
        Pages --> Tasks["/tasks/*"]
        Pages --> Admin["/admin/*"]
        
        Components --> Header["Header"]
        Components --> SideMenu["SideMenu"]
        Components --> UserMenu["UserMenu"]
        Components --> TaskComponents["Task Components"]
        Components --> ChatComponents["Chat Components"]
        
        LayoutSystem --> DefaultLayout["DefaultLayout"]
        LayoutSystem --> DashboardLayout["DashboardLayout"]
        LayoutSystem --> AdminLayout["AdminLayout"]
        LayoutSystem --> ChatLayout["ChatLayout"]
        
        NextAuth --> EmailAuth["Email Auth"]
        NextAuth --> DiscordAuth["Discord Auth"]
        NextAuth --> GoogleAuth["Google Auth"]
    end
    
    APIClients --> |"HTTP Requests"| BackendAPI["Backend API"]
    APIClients --> |"WebSocket/SSE"| InferenceAPI["Inference API"]
    
    BackendAPI --> DB[(PostgreSQL)]
    InferenceAPI --> WorkerNodes["Worker Nodes"]
```

Sources:
- [website/src/pages/_app.tsx:30-61]()
- [website/package.json:31-90]()
- [website/src/middleware.ts:1-21]()

## Key Components and Pages

### Page Structure

The application consists of several key page types organized in a hierarchical structure:

| Page Type | Route | Purpose | Layout Used |
|-----------|-------|---------|------------|
| Landing | `/` | Introduction for new users | DefaultLayout |
| Dashboard | `/dashboard` | Main hub for authenticated users | DashboardLayout |
| Chat | `/chat`, `/chat/:id` | Assistant interaction | ChatLayout |
| Auth | `/auth/signin`, `/auth/verify` | User authentication | AuthLayout |
| Tasks | `/tasks/*` | Data contribution workflows | DashboardLayout |
| Admin | `/admin/*` | Administrative tools | AdminLayout |

Sources:
- [website/src/pages/index.tsx:13-42]()
- [website/src/pages/dashboard.tsx:19-93]()
- [website/src/pages/chat/[id].tsx:13-38]()
- [website/src/pages/auth/signin.tsx:64-144]()
- [website/src/middleware.ts:6-21]()

### Component Breakdown

```mermaid
graph TD
    subgraph "Key Components"
        Header["Header Component"] --> Logo["Logo"]
        Header --> NavLinks["Navigation Links"]
        Header --> UserMenu["UserMenu"]
        Header --> LanguageSelector["LanguageSelector"]
        Header --> ColorModeToggler["ColorModeToggler"]
        
        UserMenu --> Avatar["User Avatar"]
        UserMenu --> DisplayName["Display Name"]
        UserMenu --> RoleBadge["Role Badge"]
        UserMenu --> MenuOptions["Menu Options"]
        
        SideMenu["SideMenu Component"] --> MenuItems["Menu Items"]
        SideMenu --> ActiveIndicator["Active Route Indicator"]
        
        Dashboard["Dashboard Component"] --> WelcomeCard["WelcomeCard"]
        Dashboard --> TaskOption["TaskOption"]
        Dashboard --> XPBar["XPBar"]
        Dashboard --> LeaderboardWidget["LeaderboardWidget"]
        
        ChatSection["ChatSection Component"] --> ModelSelector["Model Selector"]
        ChatSection --> MessageList["Message List"]
        ChatSection --> MessageInput["Message Input"]
    end
```

Sources:
- [website/src/components/Header/Header.tsx:40-118]()
- [website/src/components/Header/UserMenu.tsx:30-118]()
- [website/src/components/SideMenu.tsx:27-101]()
- [website/src/pages/dashboard.tsx:66-92]()

## Authentication System

The authentication system is built using NextAuth.js with multiple providers and role-based access control.

```mermaid
flowchart TD
    User["User"] --> |"Access protected route"| NextMiddleware["Next.js Middleware"]
    NextMiddleware --> |"Redirect if not authenticated"| SignInPage["/auth/signin"]
    
    SignInPage --> |"Email"| EmailAuth["Email Provider"]
    SignInPage --> |"Discord"| DiscordAuth["Discord OAuth"]
    SignInPage --> |"Google"| GoogleAuth["Google OAuth"]
    SignInPage --> |"Debug (dev only)"| DebugAuth["Debug Provider"]
    
    EmailAuth --> |"Send magic link"| UserEmail["User's Email"]
    UserEmail --> |"Click link"| AuthCallback["Auth Callback"]
    DiscordAuth --> AuthCallback
    GoogleAuth --> AuthCallback
    DebugAuth --> AuthCallback
    
    AuthCallback --> NextAuth["NextAuth.js"]
    NextAuth --> |"Create/Update"| JWT["JWT Token"]
    NextAuth --> |"Create/Update"| Session["User Session"]
    NextAuth --> |"Store"| PrismaAdapter["Prisma Adapter"]
    
    PrismaAdapter --> PostgreSQL[(PostgreSQL)]
    
    JWT --> |"Include role"| FrontendUser["Frontend User"]
    Session --> |"Upsert"| BackendUser["Backend User"]
    
    Session --> ProtectedPage["Protected Page"]
```

The authentication flow includes:
1. User attempts to access a protected route
2. Middleware checks authentication status
3. If not authenticated, user is redirected to sign-in page
4. User selects an authentication provider
5. After successful authentication, user is redirected to the original page
6. User information, including role, is stored in the JWT and session

The system supports three main roles:
- Admin: Full access to all features and admin tools
- Moderator: Access to moderation tools
- General User: Standard access to dashboard and chat

Sources:
- [website/src/pages/api/auth/[...nextauth].ts:17-246]()
- [website/src/pages/auth/signin.tsx:64-144]()
- [website/src/middleware.ts:1-21]()

## Layout System

The frontend uses a flexible layout system with several layout components that provide consistent structure and navigation across different sections of the application.

```mermaid
graph TD
    App["_app.tsx"] --> |"getLayout || DefaultLayout"| PageLayout["Page Layout"]
    
    subgraph "Layout Components"
        DefaultLayout["DefaultLayout"] --> HeaderLayout["HeaderLayout"]
        DefaultLayout --> Content1["Content"]
        DefaultLayout --> Footer["Footer"]
        
        DashboardLayout["DashboardLayout"] --> HeaderLayout
        DashboardLayout --> ToSWrapper["ToSWrapper"]
        DashboardLayout --> SideMenuLayout["SideMenuLayout"]
        DashboardLayout --> Content2["Content"]
        DashboardLayout --> SlimFooter["SlimFooter"]
        
        AdminLayout["AdminLayout"] --> HeaderLayout
        AdminLayout --> AdminSideMenu["SideMenuLayout with Admin Items"]
        AdminLayout --> Content3["Content"]
        
        ChatLayout["ChatLayout"] --> |"Reference"| HeaderLayout
        ChatLayout --> ChatSideMenu["SideMenu with Chat Items"]
        ChatLayout --> Content4["Content"]
    end
```

Each page component can specify its layout using the `getLayout` property:

```typescript
// Example usage of the layout system
SomePage.getLayout = DashboardLayout;
export default SomePage;
```

The layout system provides:
- Consistent header/footer across the application
- Section-specific navigation via the side menu
- Terms of Service acceptance enforcement for authenticated users
- Appropriate spacing and container widths

Sources:
- [website/src/components/Layout.tsx:17-74]()
- [website/src/pages/_app.tsx:30-61]()
- [website/src/components/SideMenuLayout.tsx:6-34]()
- [website/src/pages/dashboard.tsx:95]()
- [website/src/pages/chat/[id].tsx:38]()

## User Experience Flows

### Authentication Flow

The authentication flow uses NextAuth with multiple providers:

1. User clicks "Sign In" in the header
2. User is presented with provider options (Email, Discord, Google)
3. Based on the chosen provider:
   - Email: User enters email, receives magic link, clicks link to authenticate
   - Discord/Google: User is redirected to OAuth flow, grants permissions
4. After successful authentication, user is redirected to the dashboard

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Web Frontend
    participant NextAuth as NextAuth.js
    participant Provider as Auth Provider
    participant Backend as Backend API

    User->>Frontend: Click "Sign In"
    Frontend->>User: Show provider options
    
    alt Email Provider
        User->>Frontend: Enter email
        Frontend->>NextAuth: Submit email
        NextAuth->>User: Send magic link email
        User->>NextAuth: Click magic link
    else OAuth Provider (Discord/Google)
        User->>Frontend: Select provider
        Frontend->>Provider: Redirect to OAuth
        User->>Provider: Grant permissions
        Provider->>NextAuth: Return auth token
    end
    
    NextAuth->>Backend: Create/update user
    NextAuth->>Frontend: Create session
    Frontend->>User: Redirect to dashboard
```

Sources:
- [website/src/pages/auth/signin.tsx:64-144]()
- [website/src/pages/api/auth/[...nextauth].ts:108-246]()
- [website/src/components/Header/Header.tsx:17-32]()

### Dashboard and Task Flow

The dashboard serves as the central hub for authenticated users, providing access to tasks, stats, and the chat interface.

```mermaid
flowchart TD
    Dashboard["/dashboard"] --> WelcomeCard["Welcome Card"]
    Dashboard --> ChatOption["Chat Option"]
    Dashboard --> TaskOptions["Task Options"]
    Dashboard --> XPBar["XP Bar"]
    Dashboard --> Leaderboard["Leaderboard Widget"]
    
    ChatOption --> |"Click"| ChatInterface["/chat"]
    
    TaskOptions --> TaskTypes["Available Task Types"]
    TaskTypes --> |"Select"| TaskPage["/tasks/[type]"]
    
    TaskPage --> |"Complete"| SubmitTask["Submit Task"]
    SubmitTask --> |"Update"| XPBar
    SubmitTask --> |"Update"| Leaderboard
```

Sources:
- [website/src/pages/dashboard.tsx:66-92]()

## Styling and Theme

The frontend uses Chakra UI for component styling with a custom theme configuration:

```mermaid
graph TD
    subgraph "Theme System"
        Theme["theme.ts"] --> ColorModes["Color Modes"]
        Theme --> Components["Component Styles"]
        Theme --> Typography["Typography"]
        Theme --> Breakpoints["Responsive Breakpoints"]
        
        ColorModes --> LightMode["Light Mode Colors"]
        ColorModes --> DarkMode["Dark Mode Colors"]
        
        Components --> BadgeTheme["Badge Theme"]
        Components --> CardTheme["Card Theme"]
        Components --> TableTheme["Table Theme"]
        Components --> ContainerTheme["Container Theme"]
    end
    
    ChakraProvider["ChakraProvider"] --> |"Uses"| Theme
    App["_app.tsx"] --> |"Uses"| ChakraProvider
```

The styling system provides:
- Light and dark mode support with a toggle in the header
- Responsive design using Chakra UI's breakpoint system
- Consistent styling through component themes
- Markdown rendering for content with syntax highlighting

Sources:
- [website/src/styles/Theme/index.ts:1-93]()
- [website/src/pages/_app.tsx:41-57]()
- [website/src/components/Header/Header.tsx:113]()

## Internationalization

The application uses `next-i18next` for internationalization, supporting multiple languages:

```mermaid
graph TD
    subgraph "Internationalization System"
        TranslationFiles["Translation Files"] --> EnglishTranslations["English (Default)"]
        TranslationFiles --> OtherLanguages["Other Languages"]
        
        NextI18next["next-i18next"] --> |"Loads"| TranslationFiles
        NextI18next --> |"Provides"| I18nextProvider["I18nextProvider"]
        
        App["_app.tsx"] --> |"Uses"| AppWithTranslation["appWithTranslation"]
        AppWithTranslation --> |"Uses"| NextI18next
        
        Components["Components"] --> |"Use"| UseTranslation["useTranslation() Hook"]
        UseTranslation --> |"Gets"| Translations["Translations"]
    end
    
    LanguageSelector["LanguageSelector Component"] --> |"Changes"| CurrentLocale["Current Locale"]
    CurrentLocale --> |"Updates"| Translations
```

Translation files are organized by namespaces (common, chat, dashboard) and stored in JSON format in the `public/locales/` directory.

Sources:
- [website/public/locales/en/common.json:1-70]()
- [website/src/pages/_app.tsx:34-63]()
- [website/src/components/Header/Header.tsx:41-42]()

## Data Fetching and API Integration

The frontend uses SWR (Stale-While-Revalidate) for data fetching and caching:

```mermaid
sequenceDiagram
    participant Component as React Component
    participant SWR as SWR Cache
    participant APIClient as API Client
    participant Backend as Backend Service

    Component->>SWR: useSWR('/api/endpoint', get)
    SWR->>Component: Return cached data (if available)
    SWR->>APIClient: Fetch fresh data
    APIClient->>Backend: HTTP Request
    Backend->>APIClient: JSON Response
    APIClient->>SWR: Update cache
    SWR->>Component: Update with fresh data
```

The frontend communicates with two main backend services:
1. Backend API: For user management, tasks, and message data
2. Inference API: For chat functionality with the assistant

For real-time chat interaction, the frontend uses WebSockets or Server-Sent Events (SSE) to stream assistant responses.

Sources:
- [website/src/pages/dashboard.tsx:24-26]()
- [website/src/pages/chat/[id].tsx:17-22]()
- [website/src/lib/api.ts:reference]()
- [website/src/pages/_app.tsx:25-28]()

## Conclusion

The Web Frontend of Open Assistant provides a user-friendly interface for interacting with the assistant, contributing data through tasks, and participating in the community. Its modular architecture, with separate components for different features and a flexible layout system, allows for maintainability and extensibility as the project evolves.

The frontend is built with modern web technologies, including Next.js, React, and Chakra UI, and incorporates best practices for authentication, data fetching, internationalization, and responsive design.

Sources:
- [website/package.json:31-90]()
- [website/src/pages/_app.tsx:30-61]()

---

