<!-- source: DeepWiki mcp.deepwiki.com · repo TabbyML/tabby · page 5 Web UI · fetched 2026-11-19 -->

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx](ee/tabby-ui/app/(dashboard)/components/sidebar.tsx)
- [ee/tabby-ui/app/(dashboard)/layout.tsx](ee/tabby-ui/app/(dashboard)/layout.tsx)
- [ee/tabby-ui/components/header.tsx](ee/tabby-ui/components/header.tsx)
- [ee/tabby-ui/components/ui/icons.tsx](ee/tabby-ui/components/ui/icons.tsx)
- [ee/tabby-ui/lib/tabby/gql.ts](ee/tabby-ui/lib/tabby/gql.ts)
- [ee/tabby-ui/lib/tabby/query.ts](ee/tabby-ui/lib/tabby/query.ts)
- [ee/tabby-ui/package.json](ee/tabby-ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Web UI is the Next.js-based frontend web application for Tabby's Enterprise Edition, located in [ee/tabby-ui](), providing administrative and user interfaces. This page provides an overview of the frontend architecture, component organization, and integration patterns.

For detailed information about specific UI features, see [Search and Chat Interface](#5.1), [Chat Panel Component](#5.2), and [Frontend Architecture and Build System](#5.3).

## Overview

The Web UI is implemented as a Next.js 13 application located in [ee/tabby-ui]() using the App Router architecture. It is built with React 18, TypeScript, and communicates with the backend exclusively via GraphQL. The application provides interfaces for user management, system administration, repository configuration, chat functionality, and integration management.
</thinking>

**Technology Stack**

| Category | Technology | Purpose |
|----------|-----------|----------|
| Framework | Next.js 13.5.3 | Server-side rendering and routing |
| UI Library | React 18.2.0 | Component-based UI |
| Language | TypeScript 5.8.2 | Type-safe development |
| GraphQL Client | urql 4.0.6 | Data fetching and caching |
| Component Library | Radix UI | Accessible primitives |
| Styling | Tailwind CSS 3.3.3 | Utility-first CSS |
| Forms | react-hook-form 7.48.2 | Form state management |
| Validation | zod 3.22.4 | Schema validation |

Sources: [ee/tabby-ui/package.json:22-141]()

**High-Level Architecture Diagram**

```mermaid
graph TB
    subgraph "ee/tabby-ui"
        subgraph "app/(dashboard)"
            DashboardLayout["layout.tsx<br/>DashboardLayout component"]
            ProfileRoute["/profile"]
            SettingsRoute["/settings/*"]
            SystemRoute["/system"]
            JobsRoute["/jobs"]
        end
        
        subgraph "components"
            Header["header.tsx<br/>Header component"]
            Sidebar["sidebar.tsx<br/>AppSidebar component"]
            IconsLib["ui/icons.tsx<br/>IconNextChat, IconGitHub, etc."]
        end
        
        subgraph "lib/tabby"
            GqlClient["gql.ts<br/>urql Client configuration"]
            QueryLib["query.ts<br/>GraphQL operations"]
            TokenMgmt["token-management.ts<br/>JWT handling"]
        end
    end
    
    subgraph "Backend"
        GraphQLEndpoint["/graphql<br/>GraphQL API"]
        AuthEndpoint["JWT token refresh"]
    end
    
    DashboardLayout --> Header
    DashboardLayout --> Sidebar
    Header --> IconsLib
    Sidebar --> IconsLib
    
    GqlClient --> QueryLib
    GqlClient --> TokenMgmt
    GqlClient --> GraphQLEndpoint
    TokenMgmt --> AuthEndpoint
    
    ProfileRoute --> GqlClient
    SettingsRoute --> GqlClient
    SystemRoute --> GqlClient
    JobsRoute --> GqlClient
```

Sources: [ee/tabby-ui/app/(dashboard)/layout.tsx:1-26](), [ee/tabby-ui/components/header.tsx:1-67](), [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx:1-298](), [ee/tabby-ui/lib/tabby/gql.ts:1-100](), [ee/tabby-ui/lib/tabby/query.ts:1-50]()

## Application Architecture

### Directory Structure

The application follows Next.js 13+ App Router conventions with a route group-based organization:

```
ee/tabby-ui/
├── app/
│   ├── (dashboard)/           # Route group for authenticated pages
│   │   ├── layout.tsx         # Dashboard layout with LicenseBanner
│   │   ├── components/        # Dashboard-specific components
│   │   │   ├── dashboard-layout.tsx
│   │   │   └── sidebar.tsx    # Main navigation AppSidebar
│   │   ├── profile/           # User profile page
│   │   ├── settings/          # Settings pages (general, team, subscription)
│   │   ├── system/            # System information
│   │   ├── jobs/              # Background job monitoring
│   │   ├── reports/           # Analytics reports
│   │   └── activities/        # User activities
│   └── layout.tsx             # Root layout
├── components/                 # Shared components
│   ├── ui/                    # UI primitives (buttons, dialogs, etc.)
│   │   ├── icons.tsx          # Icon component library
│   │   └── sidebar.tsx        # Sidebar primitives
│   ├── header.tsx             # Top navigation header
│   ├── user-panel.tsx         # User menu dropdown
│   └── theme-toggle.tsx       # Dark mode toggle
└── lib/
    ├── tabby/
    │   ├── gql.ts             # GraphQL client setup
    │   ├── query.ts           # GraphQL query definitions
    │   └── token-management.ts # JWT token handling
    └── hooks/                 # React hooks
```

**Dashboard Layout Component**

The [app/(dashboard)/layout.tsx:14-25]() component wraps all dashboard pages with a `LicenseBanner` and the `Layout` component, which includes the sidebar and header structure.

Sources: [ee/tabby-ui/app/(dashboard)/layout.tsx:1-26]()

### Navigation System

The main navigation is implemented in [app/(dashboard)/components/sidebar.tsx:139-297]() as the `AppSidebar` component. It uses a collapsible sidebar pattern with nested menu items.

**Sidebar Menu Configuration**

The menu structure is defined in [sidebar.tsx:70-137]() as a `menus` array of type `Menu[]`:

| Menu Category | Icon | Items | Access Control |
|---------------|------|-------|----------------|
| Profile | `IconUser` | `/profile` | All Users (`allowUser: true`) |
| Information | `IconBookOpenText` | System, Jobs, Reports, Activities | Admin Only |
| Settings | `IconGear` | General, Users & Groups, Subscription | Mixed (`allowUser: true` on Settings, on team sub-item) |
| Integrations | `IconLightingBolt` | Context Providers, SSO, Mail Delivery | Admin Only |

**Role-Based Access Control**

The sidebar component:
1. Fetches current user data with `useMe()` hook at [sidebar.tsx:141]()
2. Checks `isAdmin` flag at [sidebar.tsx:142]()
3. Filters menu items based on `isAdmin || menu.allowUser` at [sidebar.tsx:187]()
4. Hides admin-only menu items from regular users

**Collapsible Behavior**

Menu items with sub-items use Radix UI's `Collapsible` component at [sidebar.tsx:190-265]() with:
- `defaultOpen` state for expanded menus
- `CollapsibleTrigger` for toggling
- `IconChevronRight` that rotates 90° when expanded at [sidebar.tsx:203]()
- `HoverCard` tooltip for collapsed state at [sidebar.tsx:197-242]()

Sources: [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx:70-137](), [ee/tabby-ui/app/(dashboard)/components/sidebar.tsx:139-297]()

## GraphQL Data Layer

### Client Configuration

The GraphQL client is configured in [lib/tabby/gql.ts:122-565]() using `urql` with a custom exchange pipeline.

**Client Initialization**

```mermaid
graph LR
    Client["new Client()<br/>lib/tabby/gql.ts:122"]
    
    subgraph "Exchange Pipeline (order matters)"
        CacheEx["cacheExchange<br/>lines 126-531"]
        AuthEx["authExchange<br/>lines 540-562"]
        ErrorEx["errorExchange<br/>error handling"]
        FetchEx["fetchExchange<br/>HTTP requests"]
        SubEx["subscriptionExchange<br/>WebSocket via graphql-ws"]
    end
    
    Client --> CacheEx
    CacheEx --> AuthEx
    AuthEx --> ErrorEx
    ErrorEx --> FetchEx
    ErrorEx --> SubEx
```

**Cache Exchange Configuration**

The `cacheExchange` at [gql.ts:126-531]() defines:

1. **Custom Cache Keys** [gql.ts:127-151]() - Entities that don't use default ID-based caching:
   - `CompletionStats: () => null` - Always fetch fresh
   - `ServerInfo: () => null` - Always fetch fresh
   - `RepositorySearch: () => null` - Query-specific results
   - `BrandingSetting: () => 'BrandingSetting'` - Singleton entity

2. **Relay Pagination Resolvers** [gql.ts:154-161]() - For cursor-based paginated queries:
   - `invitations: relayPagination()`
   - `gitRepositories: relayPagination()`
   - `webCrawlerUrls: relayPagination()`
   - `integrations: relayPagination()`
   - `threads: relayPagination()`
   - `myThreads: relayPagination()`

3. **Mutation Updates** [gql.ts:163-530]() - Manual cache updates after mutations:
   - `deleteInvitation` - Removes invitation from paginated list
   - `deleteGitRepository` - Removes repository from list
   - `upsertUserGroupMembership` - Updates group members in cache
   - `deleteThread` - Removes thread from feeds
   - And many more...

**Authentication Exchange**

The `authExchange` at [gql.ts:540-562]() handles JWT token management:
- Automatically refreshes expired tokens
- Adds `Authorization` header to requests
- Uses `tokenManager` from [lib/tabby/token-management.ts]()
- Implements token refresh with `refreshTokenMutation` from [lib/tabby/auth.ts:34]()

Sources: [ee/tabby-ui/lib/tabby/gql.ts:122-565]()

### GraphQL Query Library

All GraphQL operations are defined in [lib/tabby/query.ts:1-712]() using the `graphql` tagged template function from [@graphql-codegen]().

**Query Categories**

| Category | Query/Mutation | Lines | Purpose |
|----------|---------------|-------|---------|
| **Invitations** | `listInvitations` | 3-28 | Paginated user invitations |
| **Repositories** | `listRepositories` | 30-70 | Git repositories with job info |
| | `repositoryListQuery` | 252-265 | Simple repository list |
| | `repositorySearch` | 267-280 | Search within repository |
| | `repositorySourceListQuery` | 551-563 | Repositories with source info |
| **Jobs** | `listJobRuns` | 72-109 | Background job execution history |
| | `queryJobRunStats` | 111-119 | Job statistics (success/failed/pending) |
| | `listJobs` | 121-125 | Available job types |
| **Users** | `listSecuredUsers` | 127-163 | User list with security info |
| | `userGroupsQuery` | 295-315 | User groups with members |
| **Integrations** | `listIntegrations` | 165-200 | External integrations (GitHub, etc.) |
| | `listIntegratedRepositories` | 202-250 | Repos from integrations |
| **Threads** | `listThreads` | 329-364 | All chat threads |
| | `listMyThreads` | 366-392 | Current user's threads |
| | `listThreadMessages` | 394-497 | Messages in a thread |
| | `setThreadPersistedMutation` | 499-503 | Mark thread as saved |
| | `deleteThreadMutation` | 505-509 | Delete thread |
| **Authentication** | `ldapCredentialQuery` | 522-538 | LDAP configuration |
| | `oauthCredential` | 540-549 | OAuth provider config |
| **Content** | `listPages` | 565-600 | Documentation pages |
| | `listPageSections` | 602-702 | Page sections with attachments |
| | `brandingSettingQuery` | 704-711 | Logo and branding |
| **Context** | `contextInfoQuery` | 282-293 | Available context sources |
| | `listSourceIdAccessPolicies` | 317-327 | Access control policies |
| **Notifications** | `notificationsQuery` | 511-520 | User notifications |

**Type Safety**

All queries are fully typed using [@graphql-codegen/client-preset](), generating TypeScript types in [lib/gql/generates/graphql.ts](). The `graphql()` function returns `TypedDocumentNode` types that provide end-to-end type safety from query definition to response handling.

Sources: [ee/tabby-ui/lib/tabby/query.ts:1-712]()

## Component System

### UI Component Library

The application uses Radix UI primitives for accessible, unstyled components, styled with Tailwind CSS.

**Radix UI Components** (from [package.json:30-49, 493-552]())

| Component | Package | Usage |
|-----------|---------|-------|
| Accordion | `@radix-ui/react-accordion@1.1.2` | Collapsible sections |
| Alert Dialog | `@radix-ui/react-alert-dialog@1.0.4` | Confirmation dialogs |
| Avatar | `@radix-ui/react-avatar@1.0.4` | User profile images |
| Checkbox | `@radix-ui/react-checkbox@1.0.4` | Form checkboxes |
| Dialog | `@radix-ui/react-dialog@1.0.5` | Modal dialogs |
| Dropdown Menu | `@radix-ui/react-dropdown-menu@2.0.6` | Context menus |
| Hover Card | `@radix-ui/react-hover-card@1.0.7` | Tooltips on hover |
| Popover | `@radix-ui/react-popover@1.0.7` | Floating content |
| Select | `@radix-ui/react-select@1.2.2` | Dropdown selections |
| Switch | `@radix-ui/react-switch@1.0.3` | Toggle switches |
| Tabs | `@radix-ui/react-tabs@1.0.4` | Tab navigation |
| Tooltip | `@radix-ui/react-tooltip@1.0.7` | Hover tooltips |

**Additional UI Libraries**

| Library | Version | Purpose |
|---------|---------|---------|
| `cmdk` | 1.0.0 | Command palette (Cmd+K) |
| `lucide-react` | 0.365.0 | Icon library |
| `sonner` | 1.3.1 | Toast notifications |
| `react-day-picker` | 8.10.0 | Date picker |
| `recharts` | 2.12.4 | Charts and graphs |
| `framer-motion` | 11.11.7 | Animations |

Sources: [ee/tabby-ui/package.json:22-141]()

### Icon System

The application defines custom icon components in [components/ui/icons.tsx:1-1000]() and also imports from `lucide-react`.

**Custom SVG Icons** (sample)

| Icon Component | Lines | Purpose |
|---------------|-------|---------|
| `IconNextChat` | 61-143 | Chat bubble with gradient |
| `IconOpenAI` | 145-159 | OpenAI logo |
| `IconGitHub` | 178-192 | GitHub logo |
| `IconVercel` | 161-176 | Vercel triangle logo |
| `IconSlack` | 567-624 | Slack logo |
| `IconSpinner` | 335-347 | Loading spinner with animation |
| `IconArrowDown` | 213-225 | Down arrow |
| `IconArrowRight` | 227-239 | Right arrow |
| `IconUser` | 298-315 | User profile icon |
| `IconTrash` | 363-375 | Delete icon |
| `IconCopy` | 427-439 | Copy to clipboard |
| `IconCheck` | 441-457 | Checkmark |
| `IconFile` | 772-789 | File icon |
| `IconDirectorySolid` | 791-805 | Folder icon (filled) |
| `IconSymbolFunction` | 645-661 | Function symbol |
| `IconLogout` | 663-683 | Logout icon |

**Lucide Icons** (re-exported with standardized size)

The following icons are imported from `lucide-react` and wrapped for consistent styling:

- `IconPlus` - Plus sign at [icons.tsx:317-319]()
- `IconMoon` - Moon for dark mode at [icons.tsx:419-421]()
- `IconSun` - Sun for light mode at [icons.tsx:423-425]()
- `IconShare` - Share icon using `Share2` at [icons.tsx:512-517]()

All custom icons apply the `cn('h-4 w-4', className)` pattern for consistent sizing at 16x16px base.

Sources: [ee/tabby-ui/components/ui/icons.tsx:1-1000]()

## State Management and Data Flow

### Form Management

Forms use `react-hook-form@7.48.2` with `zod@3.22.4` validation, integrated with GraphQL mutations via the `useMutation` hook.

**Custom Mutation Hook**

The `useMutation` wrapper at [lib/tabby/gql.ts:62-98]() extends `urql`'s mutation with:
- Form error handling via `makeFormErrorHandler` at [gql.ts:100-120]()
- `onCompleted` and `onError` callbacks
- Support for `extraParams` to pass additional data to cache updates

**Form Error Handling**

The `makeFormErrorHandler` function at [gql.ts:100-120]():
1. Extracts `validation-errors` from GraphQL error extensions
2. Maps errors to form fields using `path` property
3. Sets field-level errors with `form.setError(error.path as any, error)`
4. Falls back to root-level errors for non-validation issues

### Cache Management

**Optimistic Updates**

The cache configuration at [gql.ts:532-539]() defines optimistic responses:
- `upsertUserGroupMembership() { return true }` - Assume success
- `deleteUserGroupMembership() { return true }` - Assume success

**Manual Cache Updates**

Example: After `deleteInvitation` mutation at [gql.ts:165-187]():
```typescript
cache
  .inspectFields('Query')
  .filter(field => field.fieldName === 'invitations')
  .forEach(field => {
    cache.updateQuery(
      { query: listInvitations, variables: field.arguments },
      data => {
        if (data?.invitations?.edges) {
          data.invitations.edges = data.invitations.edges.filter(
            e => e.node.id !== args.id
          )
        }
        return data
      }
    )
  })
```

This pattern:
1. Inspects all cached queries of type `invitations`
2. Filters out the deleted invitation from each cached result
3. Avoids refetching from server

Sources: [ee/tabby-ui/lib/tabby/gql.ts:62-120](), [ee/tabby-ui/lib/tabby/gql.ts:163-530]()

## Integration Points

### Backend Communication

The Web UI communicates exclusively through GraphQL over HTTP, with WebSocket support for real-time features like chat streaming and notifications.

### Authentication Integration

JWT-based authentication with automatic token refresh, supporting multiple authentication providers (OAuth, LDAP, local accounts) configured through the backend.

### Enterprise Features

The Web UI provides interfaces for all enterprise-specific functionality including user management, team organization, repository access control, integration management, and system monitoring.

Sources: [ee/tabby-ui/lib/tabby/gql.ts:34-51](), [ee/tabby-ui/lib/tabby/query.ts:522-549]()

---

