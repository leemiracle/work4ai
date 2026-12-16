<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 5 Client Packages · fetched 2026-11-19 -->

# Client Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sdk/README.md](packages/sdk/README.md)

</details>



## Purpose and scope

Client packages provide the shared entry points through which host applications and agent code interact with Kortix APIs and runtime capabilities. The SDK is described as the typed data layer for REST and agent-runtime calls; it owns Kortix-specific types and is intended to be the single package imported by host apps.[packages/sdk/README.md:3-8]() This parent page maps the client-package topics; see the child pages for implementation details.

Sources: [packages/sdk/README.md:3-8]()

## Package relationships

The client-package area is organized around four concerns: SDK clients, React session integration, API contracts and shared packages, and UI components and translations. The SDK’s intended role is to give host applications one client surface, while its own transcript format avoids requiring a harness SDK.[packages/sdk/README.md:3-8]()

| Topic | Role in the client-package overview | Details |
|---|---|---|
| SDK core and REST clients | Typed client surface for Kortix REST and agent-runtime calls | [SDK Core & REST Clients](#5.1) |
| SDK React and session sync | React hooks and session synchronization | [SDK React & Session Sync](#5.2) |
| API contract and shared packages | Shared schemas, serializers, and utilities | [API Contract & Shared Packages](#5.3) |
| UI component library and i18n | UI exports, session rendering, and localization | [UI Component Library & i18n](#5.4) |

Sources: [packages/sdk/README.md:3-8]()

### Host applications and the SDK

The README presents `createKortix` as the client entry point for both a host application and code running inside a Kortix sandbox. For a host, callers provide a backend URL and token getter; in a sandbox, the client can read `KORTIX_API_URL` and `KORTIX_TOKEN` from its environment.[packages/sdk/README.md:27-44]() For the client facade, REST clients, handles, and authentication details, see [SDK Core & REST Clients](#5.1).

Sources: [packages/sdk/README.md:27-44]()

**Diagram: Host and sandbox entry points mapped to SDK entities**

```mermaid
flowchart LR
    Host["Host application"] --> CreateHost["createKortix({ backendUrl, getToken })"]
    Sandbox["Kortix sandbox"] --> CreateSandbox["createKortix()"]
    CreateSandbox --> Env["KORTIX_API_URL + KORTIX_TOKEN"]
    CreateHost --> Client["Kortix client"]
    Env --> Client
    Client --> Workspaces["kortix.workspaces.list()"]
    Client --> ProjectSessions["kortix.project(projectId).sessions.list()"]
```

Sources: [packages/sdk/README.md:27-44]()

### Connectors as a shared client capability

The SDK exposes connector operations through top-level or project-scoped handles. The README lists catalog, search, describe, call, account, and attachment-upload operations, and notes that connector credentials remain server-side rather than entering the sandbox.[packages/sdk/README.md:46-79]() This illustrates how the SDK client surface can connect application or agent code to external systems without exposing provider credentials in that code.[packages/sdk/README.md:46-79]() For contract and shared-package details, see [API Contract & Shared Packages](#5.3).

Sources: [packages/sdk/README.md:46-79]()

**Diagram: Connector flow mapped to SDK entities**

```mermaid
flowchart LR
    Caller["Host or agent code"] --> Handle["kortix.project(projectId).connectors"]
    Handle --> Catalog["catalog() / tools() / search()"]
    Handle --> Describe["describe(action)"]
    Handle --> Call["call(action, args)"]
    Handle --> Upload["uploadAttachment(bytes, options)"]
    Call --> Server["Kortix server-side connector handling"]
    Upload --> Ref["{ $kortix_attachment: id }"]
    Ref --> Call
    Server --> Provider["Connector provider"]
```

Sources: [packages/sdk/README.md:46-79]()

### React, contracts, and UI

The remaining child pages cover React session hooks and synchronization, API-contract and shared packages, and the UI component library with translations and locale catalogs. These topics complement the SDK client surface by addressing application integration, shared data definitions, and presentation. For details, see [SDK React & Session Sync](#5.2), [API Contract & Shared Packages](#5.3), and [UI Component Library & i18n](#5.4).

Sources: [packages/sdk/README.md:3-8]()

---

