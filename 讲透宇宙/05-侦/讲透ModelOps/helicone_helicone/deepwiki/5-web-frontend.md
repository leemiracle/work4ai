<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 5 Web Frontend · fetched 2026-11-28 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/shared/authHeader.tsx](web/components/shared/authHeader.tsx)
- [web/components/shared/themed/themedDropdown.tsx](web/components/shared/themed/themedDropdown.tsx)
- [web/components/shared/themed/themedNumberDropdown.tsx](web/components/shared/themed/themedNumberDropdown.tsx)
- [web/components/shared/themed/themedTextDropDown.tsx](web/components/shared/themed/themedTextDropDown.tsx)
- [web/components/templates/dashboard/dashboardPage.tsx](web/components/templates/dashboard/dashboardPage.tsx)
- [web/components/templates/dashboard/saveFilterButton.tsx](web/components/templates/dashboard/saveFilterButton.tsx)
- [web/components/templates/dashboard/useDashboardPage.tsx](web/components/templates/dashboard/useDashboardPage.tsx)
- [web/components/templates/users/usersPage.tsx](web/components/templates/users/usersPage.tsx)
- [web/lib/hashClient.ts](web/lib/hashClient.ts)
- [web/pages/_document.tsx](web/pages/_document.tsx)
- [web/pages/dashboard.tsx](web/pages/dashboard.tsx)
- [web/pages/index.tsx](web/pages/index.tsx)
- [web/pages/requests.tsx](web/pages/requests.tsx)
- [web/public/sitemap-0.xml](web/public/sitemap-0.xml)
- [web/services/hooks/organization_layout.ts](web/services/hooks/organization_layout.ts)
- [web/services/hooks/requests.tsx](web/services/hooks/requests.tsx)

</details>



The Web Frontend is a Next.js application that provides the primary user interface for the Helicone observability platform. It serves as the main dashboard and management console where users can view LLM request analytics, manage organizations, configure settings, and interact with various observability features.

This document covers the client-side web application architecture, core pages, data management patterns, and UI component system. For backend API integration details, see [Jawn Backend Service](#4). For authentication and user management specifics, see [Authentication & Organizations](#5.2).

## Architecture Overview

The Web Frontend follows a typical Next.js application structure with server-side rendering, API routes, and a component-based architecture. It communicates with the Jawn backend service and integrates with the authentication system.

**Frontend Architecture**
```mermaid
graph TB
    subgraph "Next.js Application"
        Pages["`**Pages**
        /pages/dashboard.tsx
        /pages/requests.tsx
        /pages/index.tsx`"]
        
        Templates["`**Templates**
        dashboardPage.tsx
        RequestsPage.tsx
        usersPage.tsx`"]
        
        Components["`**Shared Components**
        authHeader.tsx
        themedDropdown.tsx
        themedTable.tsx`"]
        
        Hooks["`**Service Hooks**
        requests.tsx
        dashboard hooks
        organization_layout.ts`"]
    end
    
    subgraph "Data Layer"
        JawnClient["`**Jawn Client**
        getJawnClient()
        $JAWN_API`"]
        
        ReactQuery["`**React Query**
        useQuery()
        caching layer`"]
        
        FilterStore["`**Filter Store**
        useFilterStore()
        filterContext`"]
    end
    
    subgraph "External Services"
        JawnAPI["`**Jawn Backend**
        /v1/request/*
        /v1/organization/*`"]
        
        AuthService["`**Authentication**
        user sessions
        org context`"]
    end
    
    Pages --> Templates
    Templates --> Components
    Templates --> Hooks
    Hooks --> JawnClient
    Hooks --> ReactQuery
    Components --> FilterStore
    
    JawnClient --> JawnAPI
    Hooks --> AuthService
```

Sources: [web/pages/dashboard.tsx:1-34](), [web/components/templates/dashboard/dashboardPage.tsx:1-814](), [web/services/hooks/requests.tsx:1-390](), [web/services/hooks/organization_layout.ts:1-54]()

## Core Pages and Components

The frontend is organized around several key pages that correspond to major features of the platform. Each page follows a consistent pattern of using templates, hooks for data management, and shared components.

**Page Component Hierarchy**
```mermaid
graph TB
    subgraph "Page Routes"
        IndexPage["`**index.tsx**
        Home → signin redirect`"]
        
        DashboardPage["`**dashboard.tsx**
        Dashboard wrapper`"]
        
        RequestsPage["`**requests.tsx**
        Requests listing`"]
        
        UsersPage["`**users.tsx**
        User metrics`"]
    end
    
    subgraph "Template Components"
        DashboardTemplate["`**dashboardPage.tsx**
        useDashboardPage()
        MetricsPanel
        ResponsiveGridLayout`"]
        
        RequestsTemplate["`**RequestsPage.tsx**
        useGetRequestsWithBodies()
        ThemedTable`"]
        
        UsersTemplate["`**usersPage.tsx**
        useUsers()
        UserMetrics`"]
    end
    
    subgraph "Shared Components"
        AuthLayout["`**AuthLayout**
        navigation
        organization context`"]
        
        AuthHeader["`**authHeader.tsx**
        breadcrumbs
        actions`"]
        
        ThemedComponents["`**Themed UI**
        themedDropdown.tsx
        themedTable.tsx
        themedModal.tsx`"]
    end
    
    DashboardPage --> DashboardTemplate
    RequestsPage --> RequestsTemplate
    UsersPage --> UsersTemplate
    
    DashboardTemplate --> AuthLayout
    RequestsTemplate --> AuthLayout
    UsersTemplate --> AuthLayout
    
    DashboardTemplate --> AuthHeader
    RequestsTemplate --> AuthHeader
    UsersTemplate --> AuthHeader
    
    DashboardTemplate --> ThemedComponents
    RequestsTemplate --> ThemedComponents
    UsersTemplate --> ThemedComponents
```

### Dashboard Page

The dashboard serves as the primary analytics interface, displaying metrics, charts, and key performance indicators for LLM requests. It uses a responsive grid layout with multiple panels showing different aspects of the data.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `DashboardPage` | Main dashboard container | Grid layout, time filtering, live updates |
| `useDashboardPage` | Data management hook | Metrics aggregation, over-time data |
| `MetricsPanel` | Individual metric display | Cost, requests, tokens, latency |
| `ResponsiveGridLayout` | Layout system | Drag-and-drop, responsive breakpoints |

The dashboard implements a sophisticated data fetching pattern using multiple hooks for different metric types:

```typescript
const { metrics, overTimeData, isAnyLoading, refetch } = useDashboardPage({
  timeFilter,
  timeZoneDifference,
  dbIncrement,
  isLive,
});
```

Sources: [web/components/templates/dashboard/dashboardPage.tsx:64-814](), [web/components/templates/dashboard/useDashboardPage.tsx:1-268](), [web/pages/dashboard.tsx:1-34]()

### Requests Page

The requests page provides a detailed view of individual LLM requests with advanced filtering, sorting, and pagination capabilities. It displays request/response bodies, metadata, and allows for detailed analysis.

Sources: [web/pages/requests.tsx:1-112](), [web/services/hooks/requests.tsx:1-390]()

### Users Page

The users page shows user metrics and analytics, with support for free tier limitations and upgrade prompts. It uses a tabbed interface to separate user listings from detailed metrics.

Sources: [web/components/templates/users/usersPage.tsx:1-311]()

## Data Management and Hooks

The frontend uses a comprehensive data management system built on React Query for caching and state management, with custom hooks that encapsulate business logic and API calls.

**Data Flow Architecture**
```mermaid
graph TB
    subgraph "React Components"
        DashboardComp["`**DashboardPage**
        user interactions
        time filters`"]
        
        RequestsComp["`**RequestsPage**
        pagination
        filtering`"]
    end
    
    subgraph "Custom Hooks Layer"
        UseDashboard["`**useDashboardPage**
        useBackendMetricCall()
        metrics aggregation`"]
        
        UseRequests["`**useGetRequestsWithBodies**
        useQuery()
        request processing`"]
        
        UseOrganization["`**useOrganizationLayout**
        organization data
        filter management`"]
    end
    
    subgraph "Data Processing"
        RequestCache["`**requestBodyCache**
        Map<string, RequestBodyContent>
        size limit: 10,000`"]
        
        FilterStore["`**useFilterStore**
        filter state
        toFilterNode()`"]
        
        ReactQueryCache["`**React Query Cache**
        automatic caching
        refetch strategies`"]
    end
    
    subgraph "API Layer"
        JawnAPI["`**$JAWN_API**
        POST /v1/request/query-clickhouse
        GET /v1/request/{requestId}`"]
        
        MetricsAPI["`**Metrics Endpoints**
        /api/metrics/costOverTime
        /api/metrics/requestOverTime`"]
    end
    
    DashboardComp --> UseDashboard
    RequestsComp --> UseRequests
    
    UseDashboard --> ReactQueryCache
    UseRequests --> RequestCache
    UseRequests --> ReactQueryCache
    
    UseDashboard --> MetricsAPI
    UseRequests --> JawnAPI
    UseOrganization --> JawnAPI
    
    FilterStore --> UseDashboard
    FilterStore --> UseRequests
```

### Request Body Caching

The application implements sophisticated request body caching to optimize performance when fetching large request/response payloads:

```typescript
const requestBodyCache = new Map<string, RequestBodyContent>();

// Cache with size limit protection
requestBodyCache.set(request.request_id, content);
if (requestBodyCache.size > 10_000) {
  requestBodyCache.clear();
}
```

This caching system is used in [web/services/hooks/requests.tsx:53-186]() to avoid redundant fetches of signed URLs containing request bodies.

### Hook Patterns

The application follows consistent patterns for data management hooks:

1. **Backend Metric Calls**: Use `useBackendMetricCall` for time-series data
2. **Query Hooks**: Use React Query's `useQuery` for standard API calls  
3. **Filter Integration**: Hooks accept filter parameters and integrate with the filter store
4. **Live Updates**: Support for real-time data updates with configurable intervals

Sources: [web/services/hooks/requests.tsx:1-390](), [web/components/templates/dashboard/useDashboardPage.tsx:65-268](), [web/services/hooks/organization_layout.ts:1-54]()

## Authentication & Navigation

The frontend implements a comprehensive authentication and navigation system centered around organization context and user permissions.

**Authentication Flow**
```mermaid
graph TB
    subgraph "Route Protection"
        IndexRoute["`**index.tsx**
        getServerSideProps
        redirect to /signin`"]
        
        AuthLayout["`**AuthLayout**
        user context
        organization context`"]
        
        ProtectedPages["`**Protected Pages**
        dashboard.tsx
        requests.tsx
        users.tsx`"]
    end
    
    subgraph "Context Providers"
        OrgContext["`**useOrg()**
        currentOrg
        organization switching`"]
        
        UserSession["`**User Session**
        HeliconeUser
        authentication state`"]
        
        FilterContext["`**useFilterStore()**
        global filter state
        filter persistence`"]
    end
    
    subgraph "Navigation Components"
        AuthHeader["`**AuthHeader**
        breadcrumbs
        page actions`"]
        
        Sidebar["`**Navigation**
        organization selector
        feature access`"]
        
        UpgradeModal["`**UpgradeProModal**
        tier limitations
        upgrade prompts`"]
    end
    
    IndexRoute --> AuthLayout
    AuthLayout --> ProtectedPages
    
    AuthLayout --> OrgContext
    AuthLayout --> UserSession
    
    ProtectedPages --> AuthHeader
    ProtectedPages --> FilterContext
    
    AuthHeader --> Sidebar
    OrgContext --> UpgradeModal
```

### Organization Context

The application heavily relies on organization context for data scoping and permissions:

```typescript
const orgContext = useOrg();
const jawn = getJawnClient(orgContext?.currentOrg?.id);
```

This pattern ensures all API calls are scoped to the current organization and handles organization switching seamlessly.

### Route Protection

Pages implement server-side props to handle authentication redirects:

```typescript
export const getServerSideProps = async (context: GetServerSidePropsContext) => {
  return {
    redirect: {
      destination: "/signin",
      permanent: false,
    },
  };
};
```

Sources: [web/pages/index.tsx:22-31](), [web/components/shared/authHeader.tsx:1-61]()

## UI Component System

The frontend implements a comprehensive themed component system that provides consistent styling and behavior across the application.

### Themed Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ThemedDropdown` | Select inputs | Categories, search, custom options |
| `ThemedTextDropDown` | Text input with suggestions | Smart/raw modes, async search |
| `ThemedNumberDropdown` | Numeric value selection | Predefined options, custom input |
| `ThemedTable` | Data tables | Sorting, filtering, pagination |
| `ThemedModal` | Modal dialogs | Consistent styling, accessibility |

### Component Patterns

The themed components follow consistent patterns:

1. **Dual Mode Support**: Many components support both "smart" (dropdown) and "raw" (input) modes
2. **Async Integration**: Components support async data fetching and search
3. **Accessibility**: Full keyboard navigation and screen reader support
4. **Dark Mode**: Comprehensive dark mode support throughout

### Advanced Dropdown Features

The dropdown components implement sophisticated features like category filtering:

```typescript
const filteredOptions = Array.from(new Set([...parentOptions, query]))
  .filter(Boolean)
  .sort()
  .filter((option) => option.toLowerCase().includes(query.toLowerCase()));
```

This pattern is used across multiple dropdown components to provide flexible, searchable interfaces.

Sources: [web/components/shared/themed/themedDropdown.tsx:1-226](), [web/components/shared/themed/themedTextDropDown.tsx:1-115](), [web/components/shared/themed/themedNumberDropdown.tsx:1-101]()

The Web Frontend serves as the primary interface for the Helicone platform, providing comprehensive observability and management capabilities through a well-structured Next.js application with sophisticated data management, authentication, and UI component systems.

---

