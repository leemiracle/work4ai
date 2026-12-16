<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 5 Authentication, Session, and Middleware · fetched 2026-12-07 -->

# Authentication, Session, and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/auth/[...nextauth]/route.ts](app/api/auth/[...nextauth]/route.ts)
- [auth.ts](auth.ts)
- [components/header.tsx](components/header.tsx)
- [components/login-button.tsx](components/login-button.tsx)
- [components/theme-toggle.tsx](components/theme-toggle.tsx)
- [components/user-menu.tsx](components/user-menu.tsx)
- [middleware.ts](middleware.ts)

</details>



This section describes the mechanisms PsyDI uses to manage user identity and session state. The system primarily relies on a lightweight, cookie-based session management system rather than a full OAuth implementation, ensuring low friction for users during the personality assessment process.

## Session Management Logic

PsyDI implements a custom session handler in `auth.ts` that manages two primary pieces of state via browser cookies: a unique `userId` and a `turnCount` tracking the progress of the assessment.

### Key Session Functions

The system provides several asynchronous functions to interact with the session state:

| Function | File | Description |
| :--- | :--- | :--- |
| `auth(force)` | [auth.ts:18-31]() | Retrieves the current `userId`. If `force` is true or no cookie exists, it generates a new UUID and initializes `turnCount` to 0. |
| `setTurnCount(count)` | [auth.ts:33-42]() | Updates the `turnCount` cookie for the active user session. |
| `getTurnCount()` | [auth.ts:44-53]() | Retrieves the current assessment turn count from cookies. |
| `clear()` | [auth.ts:55-64]() | Deletes the `userId` cookie to reset the session. |

Sessions are configured with a hardcoded expiration time of 3 hours (`expireTime = 3 * 60 * 60 * 1000`) [auth.ts:16-16]().

### Authentication Data Flow

The following diagram illustrates how the `auth` function interacts with the Next.js `cookies` API to establish or retrieve a session.

**Diagram: Session Initialization Flow**
```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant Auth as "auth.ts (auth function)"
    participant Cookies as "Next.js Cookies API"
    
    Client->>Auth: Request Session (force=false)
    Auth->>Cookies: has('userId')
    alt Cookie Exists
        Cookies-->>Auth: userId value
        Auth-->>Client: {user: {id: userId}}
    else No Cookie or force=true
        Auth->>Auth: uuidv4() [auth.ts:25]
        Auth->>Cookies: set('userId', newId) [auth.ts:26]
        Auth->>Cookies: set('turnCount', '0') [auth.ts:27]
        Auth-->>Client: {user: {id: newId}}
    end
```

**Sources:**
- [auth.ts:1-64]()

## Middleware and Routing

PsyDI utilizes Next.js Middleware to intercept requests and ensure session consistency. The middleware is a direct export of the `auth` function [middleware.ts:1-1]().

### Matcher Configuration
The middleware is configured to run on all routes except for internal Next.js assets, static files, and specific API routes [middleware.ts:3-5]().

```typescript
export const config = {
  matcher: ['/((?!api|_next/static|_next/image|favicon.ico|favicon-16x16.png|apple-touch-icon.png).*)']
}
```

### NextAuth Integration
While the core logic uses the custom `auth.ts`, the codebase includes a placeholder for NextAuth in `app/api/auth/[...nextauth]/route.ts` [app/api/auth/[...nextauth]/route.ts:1-2]() and UI components like `LoginButton` [components/login-button.tsx:15-42]() and `UserMenu` [components/user-menu.tsx:26-78](). Currently, the `Header` component uses a null-session placeholder [components/header.tsx:23-23](), suggesting that the system is designed to transition to a more robust OAuth-based system (e.g., GitHub login) in the future.

**Sources:**
- [middleware.ts:1-5]()
- [app/api/auth/[...nextauth]/route.ts:1-2]()
- [components/header.tsx:22-64]()
- [components/login-button.tsx:15-42]()

## State Persistence and UI Integration

The session state influences the rendering of the primary layout, specifically within the `Header` component.

### Header Session Logic
The `Header` component checks for the presence of a user session to determine whether to display the `Sidebar` (containing chat history) or a simple logo link [components/header.tsx:27-41]().

*   **If Session Exists**: Renders `<Sidebar>` and `<UserMenu>` [components/header.tsx:28-46]().
*   **If No Session**: Renders a `<Link>` to the home page with the PsyDI logo [components/header.tsx:38-41]().

### Entity Mapping: Session to UI
The following diagram maps the session entities defined in the code to the UI components that consume them.

**Diagram: Session Data to UI Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (auth.ts)"
        S["Session Interface"] --- SID["user.id (string)"]
        S --- STC["user.turnCount (number)"]
    end

    subgraph "UI Component Space"
        H["Header Component"]
        SL["SidebarList Component"]
        UM["UserMenu Component"]
    end

    SID -->|passed as prop| SL
    SID -->|determines visibility| H
    S -->|passed as prop| UM
    STC -->|tracked via| AC["app/api/chat"]
```

**Sources:**
- [auth.ts:8-14]()
- [components/header.tsx:22-49]()
- [components/sidebar-list.tsx:31-31]() (referenced in header)
- [components/user-menu.tsx:17-19]()

## Infrastructure and KV Usage

While the immediate turn count is stored in cookies for rapid access during the chat loop [auth.ts:38-38](), persistent state such as chat history and music metadata is managed via external storage.

1.  **Vercel KV**: Used for persisting chat objects and caching music search results (e.g., in `lib/neteasecloud.ts`).
2.  **Cookie Persistence**: The `userId` acts as the primary key for looking up data in Vercel KV, bridging the ephemeral cookie-based session with persistent server-side storage.

**Sources:**
- [auth.ts:26-27]()
- [components/header.tsx:34-34]() (via `clearChats` action)

---

