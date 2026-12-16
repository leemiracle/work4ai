<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · extra page Audit Logging · fetched 2026-11-19 -->

# Audit Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-09-28T233121Z-rate-limit-the-warning-for-expected-backpressure-so-a-retry.md](.agents/skills/learnings/entries/2026-09-28T233121Z-rate-limit-the-warning-for-expected-backpressure-so-a-retry.md)
- [.agents/skills/learnings/entries/2026-09-29T234222Z-a-backfill-that-anti-joins-token-owners-against-auth-users-m.md](.agents/skills/learnings/entries/2026-09-29T234222Z-a-backfill-that-anti-joins-token-owners-against-auth-users-m.md)
- [apps/api/src/__tests__/e2e-audit-inbound.test.ts](apps/api/src/__tests__/e2e-audit-inbound.test.ts)
- [apps/api/src/__tests__/e2e-audit-worker.test.ts](apps/api/src/__tests__/e2e-audit-worker.test.ts)
- [apps/api/src/__tests__/integration-audit-session-log.test.ts](apps/api/src/__tests__/integration-audit-session-log.test.ts)
- [apps/api/src/git-proxy/audit.test.ts](apps/api/src/git-proxy/audit.test.ts)
- [apps/api/src/git-proxy/audit.ts](apps/api/src/git-proxy/audit.ts)
- [apps/api/src/middleware/auth-actor.ts](apps/api/src/middleware/auth-actor.ts)
- [apps/api/src/middleware/auth-sso.ts](apps/api/src/middleware/auth-sso.ts)
- [apps/api/src/projects/lib/project-detail-config.ts](apps/api/src/projects/lib/project-detail-config.ts)
- [apps/api/src/projects/routes/project-audit-ingestion.test.ts](apps/api/src/projects/routes/project-audit-ingestion.test.ts)
- [apps/api/src/projects/routes/project-audit.ts](apps/api/src/projects/routes/project-audit.ts)
- [apps/api/src/projects/routes/project-detail-config.test.ts](apps/api/src/projects/routes/project-detail-config.test.ts)
- [apps/api/src/projects/routes/project-detail-last-opened.test.ts](apps/api/src/projects/routes/project-detail-last-opened.test.ts)
- [apps/api/src/projects/routes/project-detail.ts](apps/api/src/projects/routes/project-detail.ts)
- [apps/api/src/projects/secret-consumer-audit-shape.test.ts](apps/api/src/projects/secret-consumer-audit-shape.test.ts)
- [apps/api/src/projects/secret-consumer-probe.test.ts](apps/api/src/projects/secret-consumer-probe.test.ts)
- [apps/api/src/projects/secrets/consumer-resolution.ts](apps/api/src/projects/secrets/consumer-resolution.ts)
- [apps/api/src/projects/secrets/envelope.ts](apps/api/src/projects/secrets/envelope.ts)
- [apps/api/src/projects/secrets/grant-policy.ts](apps/api/src/projects/secrets/grant-policy.ts)
- [apps/api/src/projects/secrets/handles.ts](apps/api/src/projects/secrets/handles.ts)
- [apps/api/src/shared/audit-db.ts](apps/api/src/shared/audit-db.ts)
- [apps/api/src/shared/audit-dedupe.test.ts](apps/api/src/shared/audit-dedupe.test.ts)
- [apps/api/src/shared/audit-dedupe.ts](apps/api/src/shared/audit-dedupe.ts)
- [apps/api/src/shared/audit-edge.test.ts](apps/api/src/shared/audit-edge.test.ts)
- [apps/api/src/shared/audit-edge.ts](apps/api/src/shared/audit-edge.ts)
- [apps/api/src/shared/audit-queue.test.ts](apps/api/src/shared/audit-queue.test.ts)
- [apps/api/src/shared/audit-queue.ts](apps/api/src/shared/audit-queue.ts)
- [apps/api/src/shared/audit-read-barrier.test.ts](apps/api/src/shared/audit-read-barrier.test.ts)
- [apps/api/src/shared/audit-schema.test.ts](apps/api/src/shared/audit-schema.test.ts)
- [apps/api/src/shared/audit-schema.ts](apps/api/src/shared/audit-schema.ts)
- [apps/api/src/shared/audit-scope.test.ts](apps/api/src/shared/audit-scope.test.ts)
- [apps/api/src/shared/audit-scope.ts](apps/api/src/shared/audit-scope.ts)
- [apps/api/src/shared/audit.ts](apps/api/src/shared/audit.ts)
- [apps/api/src/shared/gateway-logs.ts](apps/api/src/shared/gateway-logs.ts)
- [apps/api/src/shared/worker-scope.test.ts](apps/api/src/shared/worker-scope.test.ts)
- [apps/web/content/docs/audit-actions.mdx](apps/web/content/docs/audit-actions.mdx)
- [apps/web/src/components/iam/audit-display-helpers.test.ts](apps/web/src/components/iam/audit-display-helpers.test.ts)
- [apps/web/src/components/iam/audit-display-helpers.ts](apps/web/src/components/iam/audit-display-helpers.ts)
- [apps/web/src/components/iam/audit-http-routes.generated.ts](apps/web/src/components/iam/audit-http-routes.generated.ts)
- [apps/web/src/components/iam/audit-tab.tsx](apps/web/src/components/iam/audit-tab.tsx)
- [apps/web/translations/de.json](apps/web/translations/de.json)
- [apps/web/translations/en.json](apps/web/translations/en.json)
- [apps/web/translations/es.json](apps/web/translations/es.json)
- [apps/web/translations/fr.json](apps/web/translations/fr.json)
- [apps/web/translations/it.json](apps/web/translations/it.json)
- [apps/web/translations/ja.json](apps/web/translations/ja.json)
- [apps/web/translations/pt.json](apps/web/translations/pt.json)
- [apps/web/translations/sr.json](apps/web/translations/sr.json)
- [apps/web/translations/zh.json](apps/web/translations/zh.json)
- [packages/sdk/src/core/client/kortix.test.ts](packages/sdk/src/core/client/kortix.test.ts)
- [packages/sdk/src/core/client/kortix.ts](packages/sdk/src/core/client/kortix.ts)
- [packages/sdk/src/public-surface.snapshot.json](packages/sdk/src/public-surface.snapshot.json)
- [packages/sdk/src/public-type-surface.snapshot.json](packages/sdk/src/public-type-surface.snapshot.json)
- [packages/sdk/src/react/index.ts](packages/sdk/src/react/index.ts)
- [packages/shared/src/audit-route-labels.ts](packages/shared/src/audit-route-labels.ts)
- [packages/ui/dist/styles.css](packages/ui/dist/styles.css)
- [packages/ui/src/i18n/en.ts](packages/ui/src/i18n/en.ts)
- [tests/spec/end-to-end.md](tests/spec/end-to-end.md)
- [tests/spec/routes.generated.json](tests/spec/routes.generated.json)

</details>



## Purpose and Scope
This section details the audit logging subsystem within Kortix CompanyOS (`apps/api` and `apps/web`), which tracks administrative actions, project modifications, and IAM operations. It covers the audit action catalog, route labelling strategies, the asynchronous ingestion queue, storage layers, and the enterprise audit UI surface.

Sources: `apps/api/src/shared/audit.ts` [apps/api/src/shared/audit.ts:1-40](), `apps/web/src/components/iam/audit-tab.tsx` [apps/web/src/components/iam/audit-tab.tsx:1-30]()

---

## 1. Audit Action Catalog & Route Labels
Audit entries are categorized via a structured action catalog and mapped to specific HTTP route labels. The shared package defines route labels and action categories used across the Bun/Hono API service and Next.js frontend.

* **Action Definitions**: Actions correspond to discrete operations (e.g., project modifications, membership changes, secret resolutions) cataloged in `packages/shared/src/audit-route-labels.ts`.
* **Route Interception**: Middlewares and route wrappers in `apps/api/src/shared/audit.ts` inspect incoming requests, extract actor identifiers (such as JWT claims, PATs, or API keys), and capture response codes to record activity.

```mermaid
graph TD
  IncomingReq["IncomingHTTPRequest"] -->|MatchesRoute| RouteLabelResolver["auditRouteLabelsResolver"]
  RouteLabelResolver -->|ExtractsAction| ActionCatalog["ActionCatalogEntry"]
  ActionCatalog -->|DispatchesEvent| AuditQueue["AuditIngestionQueue"]

  classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language to Code Entity Space mapping for audit route labeling and action catalog dispatch.*

Sources: `packages/shared/src/audit-route-labels.ts` [packages/shared/src/audit-route-labels.ts:1-50](), `apps/api/src/shared/audit.ts` [apps/api/src/shared/audit.ts:1-75]()

---

## 2. Ingestion Queue & Data Pipeline
To prevent audit logging overhead from blocking main request threads, audit entries are funneled through an asynchronous ingestion queue before persistence.

* **Queue Implementation**: The queue (`apps/api/src/shared/audit-queue.ts`) buffers incoming audit events, applying batching and backpressure control.
* **Database Persistence**: Buffered events are written to PostgreSQL via Drizzle ORM through functions defined in `apps/api/src/shared/audit-db.ts` utilizing the schema in `apps/api/src/shared/audit-schema.ts`.

```mermaid
graph TD
  ApiRouteHandler["ApiRouteHandler"] -->|Enqueue| AuditQueueManager["auditQueue.enqueue"]
  AuditQueueManager -->|BufferBatch| WorkerProcess["AuditWorkerFlush"]
  WorkerProcess -->|Persist| DrizzleDB["db.insert(auditEventsTable)"]
  DrizzleDB -->|Commit| PostgresStore["PostgresAuditTable"]

  classDef default stroke:#000,fill:none;
```
*Figure 2: Data ingestion pipeline mapping API route handlers to asynchronous queue processing and PostgreSQL persistence.*

Sources: `apps/api/src/shared/audit-queue.ts` [apps/api/src/shared/audit-queue.ts:1-60](), `apps/api/src/shared/audit-db.ts` [apps/api/src/shared/audit-db.ts:1-50](), `apps/api/src/shared/audit-schema.ts` [apps/api/src/shared/audit-schema.ts:1-45]()

---

## 3. Audit UI Surface & Display Helpers
The frontend dashboard exposes audit logs via dedicated administrative views, formatting raw event structures into human-readable logs.

* **Component Architecture**: The `AuditTab` component (`apps/web/src/components/iam/audit-tab.tsx`) renders the audit event feed, filtering by actor, timestamp, and action category.
* **Display Formatters**: Helper utilities (`apps/web/src/components/iam/audit-display-helpers.ts`) translate raw JSON payloads and route descriptors (sourced from `apps/web/src/components/iam/audit-http-routes.generated.ts`) into localized UI strings.
* **API Endpoints**: The UI queries project and account audit logs via backend endpoints such as `apps/api/src/projects/routes/project-audit.ts`.

Sources: `apps/web/src/components/iam/audit-tab.tsx` [apps/web/src/components/iam/audit-tab.tsx:1-50](), `apps/web/src/components/iam/audit-display-helpers.ts` [apps/web/src/components/iam/audit-display-helpers.ts:1-40](), `apps/api/src/projects/routes/project-audit.ts` [apps/api/src/projects/routes/project-audit.ts:1-45]()

---

