<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 4 User Interface (Console) · fetched 2026-11-13 -->

# User Interface (Console)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/next-env.d.ts](ui/next-env.d.ts)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/app/(app)/environments/[id]/page.tsx](ui/src/app/(app)/environments/[id]/page.tsx)
- [ui/src/app/(app)/environments/page.tsx](ui/src/app/(app)/environments/page.tsx)
- [ui/src/app/hr.css](ui/src/app/hr.css)
- [ui/src/app/layout.tsx](ui/src/app/layout.tsx)
- [ui/src/app/page.tsx](ui/src/app/page.tsx)
- [ui/src/app/v2.css](ui/src/app/v2.css)
- [ui/src/components/HarnessSettings.tsx](ui/src/components/HarnessSettings.tsx)
- [ui/src/components/revamp/Shell.tsx](ui/src/components/revamp/Shell.tsx)
- [ui/src/lib/edition.ts](ui/src/lib/edition.ts)

</details>



The HarnessRouter Console is a **Next.js** application serving as the primary user interface for managing the system and interacting with coding agent tasks. It supports both hosted and self-hosted deployments via build-time edition flags implemented in the source code [ui/src/lib/edition.ts:1-46]().

The Console is responsible for routing user actions, rendering the workspace, orchestrating agent harnesses, managing integrations, and configuring environments. It communicates with the backend Gateway service exclusively through a backend-for-frontend (BFF) proxy route at `/api/harness/[...path]` [ui/src/app/api/harness/[...path]/route.ts:1-75]().

---

## Console User Interface Surface Overview

The Console UI is composed of multiple distinct surfaces, each focused on a particular domain of user interaction. Central to the UI is a shell layout component that structures the global navigation, workspace selector, and page routing.

- The **Shell** component (`ui/src/components/revamp/Shell.tsx`) delivers the header, sidebar navigation, and account menu. It manages workspace switching and filters navigation entries depending on whether the build is self-hosted or hosted [ui/src/components/revamp/Shell.tsx:1-124]().

- The primary visible surfaces and their code routes include:

| Surface             | Route / Source File                             | Description                                                                    |
| ------------------- | ---------------------------------------------- | ------------------------------------------------------------------------------ |
| Workbench           | `ui/src/app/(app)/workbench/page.tsx`          | Main interaction area for running tasks, chatting with agents, and viewing traces. |
| Harness Management  | `ui/src/app/(app)/harnesses/page.tsx`          | Managing agent harnesses, skills, MCP servers, runtime limits, and env vars.   |
| Integrations        | `ui/src/app/(app)/integrations/page.tsx`       | Configuring model providers (Anthropic, OpenAI, etc.) and media chain setup.   |
| Starter Kits        | `ui/src/app/(app)/kits/page.tsx`                | Launcher for starter kits that provision workloads and databases.              |
| API Keys            | `ui/src/app/(app)/keys/page.tsx`                | Organization API key management.                                               |
| Environments Shelf  | `ui/src/app/(app)/environments/page.tsx`        | Listing and managing reusable environments with files and package dependencies.|
| Other Pages         | Includes Quickstart, Overview, Tasks, Settings | Various auxiliary pages such as profile, plugins, API reference, and settings. |

These surfaces are integrated within the Shell to provide a consistent user experience and centralized navigation [ui/src/components/revamp/Shell.tsx:56-83]().

---

## Routing and Backend-for-Frontend (BFF) Proxy

The Console communicates with the backend HarnessRouter Gateway through an internal Next.js API route acting as a BFF proxy located at `/api/harness/[...path]` [ui/src/app/api/harness/[...path]/route.ts:1-75]().

- This proxy authenticates requests, injects internal trust headers (`x-harness-internal`), and appends scoped local tenant information (`LOCAL_ORG`, `LOCAL_MEMBER`) for self-hosted usage [ui/src/app/api/harness/[...path]/route.ts:56-75]().

- Streaming endpoints like Server-Sent Events (`text/event-stream`) are proxied unbuffered to provide real-time updates for task execution and tracing [ui/src/app/api/harness/[...path]/route.ts:9-10]().

- The proxy uses the `undici` HTTP client with extended socket and request timeouts to handle long-lived streaming connections [ui/src/app/api/harness/[...path]/route.ts:38]().

### Communication Flow Diagram: Console UI to Gateway via BFF Proxy

```mermaid
graph TD
    Browser["Next.js Browser Client"]
    Proxy["ui/src/app/api/harness/[...path]/route.ts (BFF Proxy)"]
    Undici["undici HTTP Agent"]
    Gateway["Harness Gateway Backend"]

    Browser -- "Calls /api/harness/{path}" --> Proxy
    Proxy -- "Validate session or token" --> Undici
    Undici -- "Inject x-harness-internal & tenant headers" --> Gateway
    Gateway -- "Responds with JSON or SSE stream" --> Undici
    Undici -- "Forwards response" --> Proxy
    Proxy -- "Streams chunks unbuffered" --> Browser
```

---

## Shell Layout, Design Tokens, and Edition Gating

The Console UI uses a centralized Shell component (`ui/src/components/revamp/Shell.tsx`) that assembles the application chrome: a top header, navigation sidebar with grouped items, workspace switcher, and user account menu.

Styling is standardized through CSS custom properties (variables) based on AgentStudio design tokens, reified in stylesheets like `ui/src/app/hr.css` and the re-theming `ui/src/app/v2.css` [ui/src/app/hr.css:3-18](), [ui/src/app/v2.css:1-158](). This ensures visual consistency throughout the Console, including typography, colors, spacing, and interactive states.

Edition gating logic in `ui/src/lib/edition.ts` dynamically filters navigation links and overall functionality during build time:

- In **self-hosted** builds (`SELF_HOSTED = true`), cloud-specific pages like billing and marketplace are hidden from the navigation menu [ui/src/lib/edition.ts:13-35]().

- The Shell component consumes edition flags and workspace context to display the appropriate navigation groups and items [ui/src/components/revamp/Shell.tsx:56-83]().

### Architecture and Edition Control Diagram

```mermaid
graph LR
  Layout["ui/src/app/layout.tsx"]
  Shell["ui/src/components/revamp/Shell.tsx"]
  Edition["ui/src/lib/edition.ts"]
  CSS["ui/src/app/hr.css & v2.css"]
  Nav["Rendered Sidebar Navigation"]
  Tokens["CSS Variable Tokens (--uic-*)"]

  Layout --> CSS
  Layout --> Shell
  Shell --> Edition
  Edition -- "Filters navigation for self-hosted" --> Nav
  CSS -- "Provides design tokens for theming" --> Tokens
```

---

## Authentication Gate and Session Management

At the root application entry (`ui/src/app/page.tsx`), authentication state is checked on the client side:

- For hosted editions, users are redirected to either their Workbench or the login page depending on the presence of a valid session token [ui/src/app/page.tsx:1-19]().

- Self-hosted instances skip login and start users directly at the Harness management page [ui/src/app/page.tsx:14-18]().

Authenticated sessions propagate credentials via cookies or local storage and are validated by the BFF proxy for API requests [ui/src/app/api/harness/[...path]/route.ts]().

---

## Summary and Next Steps

The Console is a comprehensive Next.js-based interface to HarnessRouter, consolidating various facets of agent orchestration, environment management, and integrations. It provides consistent navigation and intelligent edition gating, communicating securely with the Gateway backend via a dedicated BFF proxy.

For detailed technical information about the individual console surfaces and features, please refer to the following child pages:

- **[Workbench and Task Execution](#4.1)** — Primary task execution workspace with streaming chat agents, state machine interaction, multi-channel synchronization, session sharing, and Studio traces.

- **[Harness Management](#4.2)** — Harnesses page and detailed HarnessSettings editor for creating and editing custom harnesses, skills, MCP servers, tool restrictions, runtime limits, environment variables, and logos.

- **[Integrations and Provider Configuration](#4.3)** — Configuration of model providers, canonical model maps, servable models/pricing visibility, and media chain setup.

- **[Starter Kits](#4.4)** — Starter Kits surface for one-click deployment, idempotent launch flows, and build-time kit installation.

- **[Authentication and Session Security](#4.5)** — Self-host authentication flows, middleware gating, session cookies, credential storage, and authenticated API routes.

- **[Other Console Surfaces](#4.6)** — Additional pages including Quickstart, Overview, Tasks, Keys, Settings, Plugins, Environments shelf, Profile, and API reference.

---

**Sources:**  
- [ui/src/app/api/harness/[...path]/route.ts:1-75]()  
- [ui/src/components/revamp/Shell.tsx:1-124]()  
- [ui/src/lib/edition.ts:1-46]()  
- [ui/src/app/hr.css:3-18]()  
- [ui/src/app/v2.css:1-158]()  
- [ui/src/app/layout.tsx:6-19]()  
- [ui/src/app/page.tsx:1-19]()

---

