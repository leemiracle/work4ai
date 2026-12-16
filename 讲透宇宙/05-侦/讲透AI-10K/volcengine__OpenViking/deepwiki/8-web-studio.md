<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 8 Web Studio · fetched 2026-11-19 -->

# Web Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-studio/src/components/app-shell.tsx](web-studio/src/components/app-shell.tsx)
- [web-studio/src/hooks/use-app-connection.test.ts](web-studio/src/hooks/use-app-connection.test.ts)
- [web-studio/src/hooks/use-app-connection.tsx](web-studio/src/hooks/use-app-connection.tsx)
- [web-studio/src/i18n/locales/en.ts](web-studio/src/i18n/locales/en.ts)
- [web-studio/src/i18n/locales/en/memory-templates.ts](web-studio/src/i18n/locales/en/memory-templates.ts)
- [web-studio/src/i18n/locales/en/workspace.ts](web-studio/src/i18n/locales/en/workspace.ts)
- [web-studio/src/i18n/locales/zh-CN.ts](web-studio/src/i18n/locales/zh-CN.ts)
- [web-studio/src/i18n/locales/zh-CN/memory-templates.ts](web-studio/src/i18n/locales/zh-CN/memory-templates.ts)
- [web-studio/src/i18n/locales/zh-CN/workspace.ts](web-studio/src/i18n/locales/zh-CN/workspace.ts)
- [web-studio/src/lib/admin.ts](web-studio/src/lib/admin.ts)
- [web-studio/src/lib/memory-templates.test.ts](web-studio/src/lib/memory-templates.test.ts)
- [web-studio/src/lib/memory-templates.ts](web-studio/src/lib/memory-templates.ts)
- [web-studio/src/lib/ov-client/client.test.ts](web-studio/src/lib/ov-client/client.test.ts)
- [web-studio/src/lib/ov-client/client.ts](web-studio/src/lib/ov-client/client.ts)
- [web-studio/src/routeTree.gen.ts](web-studio/src/routeTree.gen.ts)
- [web-studio/src/routes/settings/route.tsx](web-studio/src/routes/settings/route.tsx)
- [web-studio/src/routes/users/-components/memory-templates-page.test.tsx](web-studio/src/routes/users/-components/memory-templates-page.test.tsx)
- [web-studio/src/routes/users/-components/memory-templates-page.tsx](web-studio/src/routes/users/-components/memory-templates-page.tsx)
- [web-studio/src/routes/users/memory-templates.tsx](web-studio/src/routes/users/memory-templates.tsx)
- [web-studio/src/routes/users/route.test.ts](web-studio/src/routes/users/route.test.ts)
- [web-studio/src/routes/users/route.tsx](web-studio/src/routes/users/route.tsx)

</details>



The OpenViking Web Studio is a management interface built as a Single Page Application (SPA). It provides a graphical environment for managing Viking resources, interacting with sessions, performing semantic retrieval, and configuring system-wide settings. It serves as the primary control plane for administrators and a workspace for developers to test agent context and memory.

### Architecture Overview

The Web Studio is built using a modern React stack, leveraging **Vite** for the build pipeline and **TanStack Router** for type-safe routing [web-studio/src/routeTree.gen.ts:7-22](). It communicates with the OpenViking server via an asynchronous HTTP client that wraps an auto-generated SDK.

#### Technology Stack
*   **Framework:** React 18+
*   **Routing:** TanStack Router [web-studio/src/routeTree.gen.ts:160-220]()
*   **State Management & Data Fetching:** TanStack Query (React Query) [web-studio/src/hooks/use-app-connection.tsx:2]()
*   **Styling:** Tailwind CSS with Shadcn UI components [web-studio/src/components/app-shell.tsx:23-47]()
*   **API Layer:** Axios with a custom adapter pattern (`OvClientAdapter`) [web-studio/src/lib/ov-client/client.ts:10-14](), [web-studio/src/lib/ov-client/client.ts:153-177]()
*   **Internationalization:** i18next with support for English and Chinese [web-studio/src/i18n/locales/en.ts:1](), [web-studio/src/i18n/locales/zh-CN.ts:1]()

#### Component & Logic Structure
The Studio bridges user interactions to the backend through specialized hooks and library functions.

OpenViking Web Studio Architecture
```mermaid
graph TD
    subgraph "UI Layer (React)"
        Shell["AppShell Component"]
        Routes["TanStack Router (routeTree.gen.ts)"]
        Components["Feature Components (Playground, Retrieval, etc.)"]
    end

    subgraph "State & Data Layer"
        Conn["useAppConnection Hook"]
        Query["TanStack Query"]
        Store["LocalStorage (ov_console_connection)"]
    end

    subgraph "API Client Layer"
        Adapter["OvClientAdapter (client.ts)"]
        GenClient["Generated SDK Client (client.gen.ts)"]
        Axios["Axios Instance + Interceptors"]
    end

    Shell --> Routes
    Routes --> Components
    Components --> Conn
    Components --> Query
    Query --> Adapter
    Conn --> Store
    Adapter --> GenClient
    GenClient --> Axios
    Axios -- "HTTP Request (X-API-Key / X-OpenViking-Account)" --> Backend["OpenViking Server"]

    style Shell stroke-dasharray: 5 5
    style Adapter stroke-width: 2px
```
**Sources:** [web-studio/src/components/app-shell.tsx:48-60](), [web-studio/src/lib/ov-client/client.ts:153-177](), [web-studio/src/hooks/use-app-connection.tsx:38-56](), [web-studio/src/routeTree.gen.ts:98-145]()

### Main Features and Navigation

The Studio organizes functionality into several core routes accessible via the sidebar in the `AppShell` component [web-studio/src/components/app-shell.tsx:81-138]().

| Route | Code Identifier | Purpose |
| :--- | :--- | :--- |
| **Home** | `/home` | Dashboard showing context commit statistics and data scale [web-studio/src/i18n/locales/en/activity.ts:17-19](). |
| **Playground** | `/playground` | Interactive interface to test agent context, session actions, and memory extraction [web-studio/src/components/app-shell.tsx:96-100](). |
| **Retrieval** | `/retrieval` | Tools for searching Viking resources using semantic or keyword queries [web-studio/src/routeTree.gen.ts:104](). |
| **Sessions** | `/sessions` | Management of conversation threads, message history, and memory commits [web-studio/src/components/app-shell.tsx:132-136](). |
| **Tasks** | `/tasks` | Monitoring background work like resource processing and reindexing [web-studio/src/i18n/locales/en/workspace.ts:55-57](). |
| **Monitoring** | `/monitoring` | View real-time health and metrics for OpenViking components [web-studio/src/i18n/locales/en/workspace.ts:83-85](). |
| **Request Logs** | `/request-logs` | Review detailed logs of requests made to the OpenViking server [web-studio/src/i18n/locales/en/workspace.ts:43-45](). |
| **Settings** | `/settings` | Connection configuration, identity management, and API key rotation [web-studio/src/routes/settings/route.tsx:124-193](). |
| **Users** | `/users` | User and permission management, including memory templates [web-studio/src/routes/users/route.tsx:137-178](). |

For a detailed breakdown of UI capabilities, see **[Web Studio Overview and Features](#8.1)**.

### Connection and Identity Management

A central feature of the Web Studio is its ability to handle multiple authentication modes and tenant identities. The `useAppConnection` hook manages the `ConnectionDraft` state, which includes the `baseUrl`, `apiKey`, `adminApiKey`, `accountId`, and `userId` [web-studio/src/hooks/use-app-connection.tsx:17-23]().

#### Server Modes
The Studio automatically detects the server's operating mode via `detectServerMode` [web-studio/src/hooks/use-app-connection.tsx:9]() to adjust the UI:
*   **Dev Mode:** Server-managed identity; credentials usually not required [web-studio/src/lib/admin.ts:194-199]().
*   **API Key Mode:** Requires `X-API-Key` for all requests [web-studio/src/lib/ov-client/client.ts:187-192]().
*   **Trusted Mode:** Relies on `X-OpenViking-Account` and `X-OpenViking-User` headers for identity propagation [web-studio/src/lib/ov-client/client.ts:193-199]().

For details on the API client implementation and OAuth flows, see **[Web Studio API Client and Authentication](#8.2)**.

### Data Flow: Session Management Example

The following diagram illustrates how the Web Studio interacts with the server to manage conversation sessions, specifically how the `fetchSessionMessages` function coordinates with the generated client.

Session Management Data Flow
```mermaid
sequenceDiagram
    participant UI as "Session Thread (UI)"
    participant API as "fetchSessionMessages (api.ts)"
    participant Client as "ovClient (client.ts)"
    participant SDK as "getSessionIdContext (sdk.gen.ts)"
    participant Server as "OpenViking Server"

    UI->>API: fetchSessionMessages(sessionId)
    API->>SDK: getSessionIdContext({ path: { session_id } })
    SDK->>Client: Execute Axios Request via Instance
    Client->>Server: GET /api/v1/sessions/{id}/context
    Server-->>Client: 200 OK (SessionContextResult)
    Client-->>API: Return JSON Messages
    API->>API: deduplicateMessages()
    API-->>UI: Return Message[]
    UI->>UI: Render Thread
```
**Sources:** [web-studio/src/lib/sessions/api.ts:161-204](), [web-studio/src/lib/ov-client/client.ts:207-231](), [web-studio/src/routes/playground/-components/terminal-panel.tsx:37-46]()

### Child Pages
*   **[Web Studio Overview and Features](#8.1)**: Deep dive into the SPA technology stack, i18n implementation, and specific route features like the Task Center and Context Explorer.
*   **[Web Studio API Client and Authentication](#8.2)**: Technical details on the `OvClientAdapter`, request interceptors for telemetry injection, and the API key management strategy.

**Sources:**
*   `web-studio/src/routeTree.gen.ts`
*   `web-studio/src/components/app-shell.tsx`
*   `web-studio/src/hooks/use-app-connection.tsx`
*   `web-studio/src/lib/ov-client/client.ts`
*   `web-studio/src/lib/sessions/api.ts`
*   `web-studio/src/i18n/locales/en.ts`
*   `web-studio/src/i18n/locales/zh-CN.ts`
*   `web-studio/src/routes/settings/route.tsx`
*   `web-studio/src/routes/playground/-components/context-explorer.tsx`
*   `web-studio/src/routes/playground/-components/terminal-panel.tsx`
*   `web-studio/src/lib/admin.ts`
*   `web-studio/src/routes/users/route.tsx`

---

