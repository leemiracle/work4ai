<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 2 coderd Control Plane · fetched 2026-11-13 -->

# coderd Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/server.go](cli/server.go)
- [cli/server_test.go](cli/server_test.go)
- [cli/testdata/coder_server_--help.golden](cli/testdata/coder_server_--help.golden)
- [cli/testdata/server-config.yaml.golden](cli/testdata/server-config.yaml.golden)
- [coderd/apidoc/docs.go](coderd/apidoc/docs.go)
- [coderd/apidoc/swagger.json](coderd/apidoc/swagger.json)
- [coderd/coderd.go](coderd/coderd.go)
- [coderd/database/dbauthz/dbauthz.go](coderd/database/dbauthz/dbauthz.go)
- [coderd/database/dbauthz/dbauthz_test.go](coderd/database/dbauthz/dbauthz_test.go)
- [coderd/database/dbgen/dbgen.go](coderd/database/dbgen/dbgen.go)
- [coderd/database/dbmetrics/querymetrics.go](coderd/database/dbmetrics/querymetrics.go)
- [coderd/database/dbmock/dbmock.go](coderd/database/dbmock/dbmock.go)
- [coderd/database/dump.sql](coderd/database/dump.sql)
- [coderd/database/models.go](coderd/database/models.go)
- [coderd/database/querier.go](coderd/database/querier.go)
- [coderd/database/querier_test.go](coderd/database/querier_test.go)
- [coderd/database/queries.sql.go](coderd/database/queries.sql.go)
- [codersdk/deployment.go](codersdk/deployment.go)
- [docs/reference/api/enterprise.md](docs/reference/api/enterprise.md)
- [docs/reference/api/general.md](docs/reference/api/general.md)
- [docs/reference/api/schemas.md](docs/reference/api/schemas.md)
- [enterprise/cli/testdata/coder_server_--help.golden](enterprise/cli/testdata/coder_server_--help.golden)
- [site/src/api/typesGenerated.ts](site/src/api/typesGenerated.ts)

</details>



## Purpose and scope

`coderd` is the service started by `coder server`: its API connects workspaces, provisioners, and users, stores its state in Postgres, and is the only service in the documented architecture that communicates with Postgres [coderd/apidoc/swagger.json:1-5](). The `coderd` package imports the database, HTTP middleware, RBAC, provisioning, agent API, AI, telemetry, and notification packages, making it the integration point for these server-side subsystems [coderd/coderd.go:47-116]().

This page maps those responsibilities at a high level. Follow the child pages for implementation details.

Sources: [coderd/apidoc/swagger.json:1-5](), [coderd/coderd.go:47-116]()

---

## Core API server: routing and middleware

The control plane exposes an HTTP API documented in Swagger, with routes representing API operations and schemas [coderd/apidoc/swagger.json:18-51](). The `coderd` package imports `httpmw` and the shared HTTP middleware package, alongside the API and server subsystems [coderd/coderd.go:73-76](), [coderd/coderd.go:110-116](). Its Swagger UI is configured to use `/swagger/doc.json` and send credentials through an authorization header rather than cookies [coderd/coderd.go:124-155]().

The generated API reference and SDK-facing types form part of the boundary between the server and its clients [coderd/apidoc/swagger.json:1-18](), [docs/reference/api/schemas.md:1-8](), [site/src/api/typesGenerated.ts:1-13](). For details, see [HTTP API & SDK Surface](#2.1).

Sources: [coderd/apidoc/swagger.json:1-51](), [coderd/coderd.go:73-76](), [coderd/coderd.go:110-155](), [docs/reference/api/schemas.md:1-8](), [site/src/api/typesGenerated.ts:1-13]()

---

## Persistence: database layer

The database package provides the server’s persistence interface, with generated `sqlc` query code and a generated `sqlcQuerier` interface [coderd/database/queries.sql.go:1-16](), [coderd/database/querier.go:1-14](). The query surface includes operations used by multiple subsystems, such as provisioner job acquisition, notification message acquisition, workspace activity updates, and AI Bridge reporting [coderd/database/querier.go:23-54](), [coderd/database/querier.go:85-107]().

Database wrappers add cross-cutting behavior around the store: `dbauthz` applies authorization checks, while `dbmetrics.NewQueryMetrics` instruments database calls [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](). For details, see [Database Layer](#2.2).

Sources: [coderd/database/queries.sql.go:1-16](), [coderd/database/querier.go:1-14](), [coderd/database/querier.go:23-54](), [coderd/database/querier.go:85-107](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60]()

---

## Authentication, RBAC and authorization

The API surface includes session-token-protected operations, and the database schema defines API key scopes for resources and actions including workspaces, templates, users, and audit logs [coderd/apidoc/swagger.json:130-155](), [coderd/database/dbauthz/dbauthz_test.go:193-195](). The `dbauthz` store wrapper expects an authorization actor in the request context and calls the configured RBAC authorizer before permitting an action on an object [coderd/database/dbauthz/dbauthz.go:106-150]().

The API documentation also includes OAuth authorization-server metadata endpoints [coderd/apidoc/swagger.json:18-50](). For details, see [Authentication, RBAC and Authorization](#2.3).

Sources: [coderd/apidoc/swagger.json:18-50](), [coderd/apidoc/swagger.json:130-155](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbauthz/dbauthz_test.go:193-195]()

---

## Observability: telemetry, metrics, and notifications

The database metrics wrapper records query latency and counts, labeling counts with the HTTP route, method, and query name [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/dbmetrics/querymetrics.go:76-90](). The database interface also exposes operations for notification message acquisition and AI Bridge telemetry summaries, connecting persistence-backed work to the broader observability and notification subsystems [coderd/database/querier.go:23-34](), [coderd/database/querier.go:85-90]().

The server imports Prometheus metrics, telemetry, metrics-cache, and notifications packages as part of its subsystem wiring [coderd/coderd.go:26-32](), [coderd/coderd.go:78-95](). For details, see [Observability: Telemetry, Metrics, Notifications](#2.4).

Sources: [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/dbmetrics/querymetrics.go:76-90](), [coderd/database/querier.go:23-34](), [coderd/database/querier.go:85-90](), [coderd/coderd.go:26-32](), [coderd/coderd.go:78-95]()

---

## Subsystems and extensibility

`coderd` imports packages for workspace provisioning, agent APIs, AI Bridge, chat runtime, tailnet, notifications, telemetry, and OAuth2 provider functionality [coderd/coderd.go:47-60](), [coderd/coderd.go:76-110](). These packages share the control plane’s database-backed state and API boundary; the generated database interface, for example, includes operations spanning provisioner jobs, workspace activity, chats, and AI Bridge telemetry [coderd/database/querier.go:35-54](), [coderd/database/querier.go:85-107]().

For details on workspace and provisioning flows, see [Workspaces, Templates and Provisioning](#3). For the agent, chat, AI Gateway, and enterprise architecture, see [Workspace Agent](#4), [Coder Agents (AI Chat Backend)](#5), [AI Gateway (aibridge)](#6), and [Enterprise and Licensing](#9).

Sources: [coderd/coderd.go:47-60](), [coderd/coderd.go:76-110](), [coderd/database/querier.go:35-54](), [coderd/database/querier.go:85-107]()

---

## Diagram: HTTP requests and database authorization

This diagram maps system responsibilities to the packages and types that implement them [coderd/coderd.go:73-76](), [coderd/coderd.go:110-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/querier.go:1-14]().

```mermaid
graph TD
  Client["codersdk / API client"] --> Router["coderd HTTP API"]
  Router --> Middleware["httpmw"]
  Middleware --> Handler["coderd handlers and subsystems"]
  Handler --> AuthzStore["dbauthz.querier"]
  AuthzStore --> Authorizer["rbac.Authorizer"]
  AuthzStore --> Store["database.Store"]
  Store --> Queries["sqlcQuerier / generated queries"]
  Queries --> Postgres["Postgres"]
```

Sources: [coderd/coderd.go:73-76](), [coderd/coderd.go:110-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/querier.go:1-14](), [coderd/apidoc/swagger.json:1-5]()

---

## Diagram: database store wrappers and metrics

The `dbauthz` wrapper delegates to a `database.Store`, while `dbmetrics.NewQueryMetrics` wraps a store to instrument query calls [coderd/database/dbauthz/dbauthz.go:106-132](), [coderd/database/dbmetrics/querymetrics.go:32-60]().

```mermaid
graph TD
  Caller["coderd handler or subsystem"] --> Authz["dbauthz.querier"]
  Authz --> Store["database.Store"]
  Store --> Queries["sqlcQuerier"]
  Queries --> Postgres["Postgres"]
  Authz -.-> RBAC["rbac.Authorizer"]
  Metrics["dbmetrics.NewQueryMetrics"] -.-> Store
  Metrics --> QueryMetrics["queryLatencies / queryCounts"]
```

Sources: [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/querier.go:1-14]()

---

## System overview

| Area | Role in the control plane | Details |
|---|---|---|
| HTTP API and SDK | API routes, middleware, SDK surface, and generated API reference [coderd/coderd.go:73-76](), [coderd/apidoc/swagger.json:1-18]() | See [HTTP API & SDK Surface](#2.1) |
| Database | Postgres-backed store, generated queries, authorization and metrics wrappers [coderd/apidoc/swagger.json:1-5](), [coderd/database/dbauthz/dbauthz.go:106-132](), [coderd/database/dbmetrics/querymetrics.go:32-60]() | See [Database Layer](#2.2) |
| Authentication and RBAC | API key scopes and context-based authorization checks [coderd/database/dbauthz/dbauthz_test.go:193-195](), [coderd/database/dbauthz/dbauthz.go:138-150]() | See [Authentication, RBAC and Authorization](#2.3) |
| Observability and notifications | Metrics, telemetry, and notification-related server components [coderd/coderd.go:78-95](), [coderd/database/querier.go:23-34]() | See [Observability: Telemetry, Metrics, Notifications](#2.4) |
| Workspaces and provisioning | Server imports for `provisionerdserver`, `wsbuilder`, and workspace orchestration [coderd/coderd.go:83-103]() | See [Workspaces, Templates and Provisioning](#3) |
| Workspace agent | Server imports for `agentapi` [coderd/coderd.go:47-49]() | See [Workspace Agent](#4) |
| AI chat runtime | Server imports for `chatd`, `chatloop`, and `chatprovider` [coderd/coderd.go:105-108]() | See [Coder Agents (AI Chat Backend)](#5) |
| AI Gateway | Server imports for `aibridge` and `aibridgedserver` [coderd/coderd.go:49-52]() | See [AI Gateway (aibridge)](#6) |
| Enterprise | Enterprise-specific API documentation and server wiring are covered in the enterprise section [coderd/apidoc/swagger.json:18-50]() | See [Enterprise and Licensing](#9) |

Sources: [coderd/coderd.go:47-52](), [coderd/coderd.go:73-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/querier.go:23-34](), [coderd/database/dbauthz/dbauthz_test.go:193-195](), [coderd/apidoc/swagger.json:1-18]()

---

## Summary

`coderd` is the API service that connects users, workspaces, and provisioners while owning the Postgres connection in the documented architecture [coderd/apidoc/swagger.json:1-5](). Its package imports show how the HTTP API is integrated with middleware, database access, RBAC, provisioning, workspace agents, AI services, telemetry, and notifications [coderd/coderd.go:47-116](). Authorization and metrics can be applied at the database-store boundary through `dbauthz` and `dbmetrics` [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60]().

For subsystem details, see [HTTP API & SDK Surface](#2.1), [Database Layer](#2.2), [Authentication, RBAC and Authorization](#2.3), and [Observability: Telemetry, Metrics, Notifications](#2.4).

Sources: [coderd/apidoc/swagger.json:1-5](), [coderd/coderd.go:47-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60]()

---

