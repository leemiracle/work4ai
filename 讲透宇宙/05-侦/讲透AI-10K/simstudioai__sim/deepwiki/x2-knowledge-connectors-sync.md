<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · extra page Knowledge Connectors & Sync · fetched 2026-11-19 -->

# Knowledge Connectors & Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/integrations/atlassian-service-account.mdx](apps/docs/content/docs/integrations/atlassian-service-account.mdx)
- [apps/docs/content/docs/knowledgebase/connectors.mdx](apps/docs/content/docs/knowledgebase/connectors.mdx)
- [apps/sim/app/api/knowledge/[id]/connectors/[connectorId]/access/route.ts](apps/sim/app/api/knowledge/[id]/connectors/[connectorId]/access/route.ts)
- [apps/sim/app/api/knowledge/[id]/connectors/[connectorId]/route.ts](apps/sim/app/api/knowledge/[id]/connectors/[connectorId]/route.ts)
- [apps/sim/app/o/[organizationId]/settings/components/integrations/search-source-setup.test.tsx](apps/sim/app/o/[organizationId]/settings/components/integrations/search-source-setup.test.tsx)
- [apps/sim/app/o/[organizationId]/settings/integrations/sources/[connectorId]/source-detail.test.tsx](apps/sim/app/o/[organizationId]/settings/integrations/sources/[connectorId]/source-detail.test.tsx)
- [apps/sim/app/o/[organizationId]/settings/integrations/sources/[connectorId]/source-detail.tsx](apps/sim/app/o/[organizationId]/settings/integrations/sources/[connectorId]/source-detail.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/add-connector-modal/add-connector-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/add-connector-modal/add-connector-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connector-access-field/connector-access-field.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connector-access-field/connector-access-field.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connector-selector-field/connector-selector-field.test.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connector-selector-field/connector-selector-field.test.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connector-selector-field/connector-selector-field.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connector-selector-field/connector-selector-field.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connectors-section/connectors-section.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/connectors-section/connectors-section.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/connector-settings-fields.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/connector-settings-fields.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/edit-connector-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/edit-connector-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/use-connector-settings-form.test.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/use-connector-settings-form.test.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/use-connector-settings-form.ts](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/edit-connector-modal/use-connector-settings-form.ts)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/hooks/use-connector-config-fields.ts](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/hooks/use-connector-config-fields.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/credential-selector/credential-selector.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/credential-selector/credential-selector.tsx)
- [apps/sim/connectors/all-selection.test.ts](apps/sim/connectors/all-selection.test.ts)
- [apps/sim/connectors/confluence/attachments.test.ts](apps/sim/connectors/confluence/attachments.test.ts)
- [apps/sim/connectors/confluence/attachments.ts](apps/sim/connectors/confluence/attachments.ts)
- [apps/sim/connectors/confluence/permissions.test.ts](apps/sim/connectors/confluence/permissions.test.ts)
- [apps/sim/connectors/confluence/permissions.ts](apps/sim/connectors/confluence/permissions.ts)
- [apps/sim/connectors/dropbox/dropbox.ts](apps/sim/connectors/dropbox/dropbox.ts)
- [apps/sim/connectors/github/github.ts](apps/sim/connectors/github/github.ts)
- [apps/sim/connectors/gitlab/meta.ts](apps/sim/connectors/gitlab/meta.ts)
- [apps/sim/connectors/google-chat/google-chat.ts](apps/sim/connectors/google-chat/google-chat.ts)
- [apps/sim/connectors/google-drive/google-drive.ts](apps/sim/connectors/google-drive/google-drive.ts)
- [apps/sim/connectors/onedrive/onedrive.ts](apps/sim/connectors/onedrive/onedrive.ts)
- [apps/sim/connectors/permission-scoped-listing.test.ts](apps/sim/connectors/permission-scoped-listing.test.ts)
- [apps/sim/connectors/sharepoint/meta.ts](apps/sim/connectors/sharepoint/meta.ts)
- [apps/sim/connectors/sharepoint/sharepoint.test.ts](apps/sim/connectors/sharepoint/sharepoint.test.ts)
- [apps/sim/connectors/sharepoint/sharepoint.ts](apps/sim/connectors/sharepoint/sharepoint.ts)
- [apps/sim/connectors/slack/meta.ts](apps/sim/connectors/slack/meta.ts)
- [apps/sim/connectors/types.ts](apps/sim/connectors/types.ts)
- [apps/sim/connectors/utils.test.ts](apps/sim/connectors/utils.test.ts)
- [apps/sim/connectors/utils.ts](apps/sim/connectors/utils.ts)
- [apps/sim/hooks/queries/kb/connectors.ts](apps/sim/hooks/queries/kb/connectors.ts)
- [apps/sim/lib/api/contracts/knowledge/connectors.ts](apps/sim/lib/api/contracts/knowledge/connectors.ts)
- [apps/sim/lib/credential-groups/standard-oauth-provider.ts](apps/sim/lib/credential-groups/standard-oauth-provider.ts)
- [apps/sim/lib/knowledge/__integration__/connector-lease-pages.integration.ts](apps/sim/lib/knowledge/__integration__/connector-lease-pages.integration.ts)
- [apps/sim/lib/knowledge/__integration__/connector-save-concurrency.integration.ts](apps/sim/lib/knowledge/__integration__/connector-save-concurrency.integration.ts)
- [apps/sim/lib/knowledge/__integration__/listing-continuation.integration.ts](apps/sim/lib/knowledge/__integration__/listing-continuation.integration.ts)
- [apps/sim/lib/knowledge/__integration__/member-document-lifecycle.integration.ts](apps/sim/lib/knowledge/__integration__/member-document-lifecycle.integration.ts)
- [apps/sim/lib/knowledge/__integration__/member-scope-renewal.integration.ts](apps/sim/lib/knowledge/__integration__/member-scope-renewal.integration.ts)
- [apps/sim/lib/knowledge/__integration__/scale.integration.ts](apps/sim/lib/knowledge/__integration__/scale.integration.ts)
- [apps/sim/lib/knowledge/application/connector-access.test.ts](apps/sim/lib/knowledge/application/connector-access.test.ts)
- [apps/sim/lib/knowledge/application/connector-access.ts](apps/sim/lib/knowledge/application/connector-access.ts)
- [apps/sim/lib/knowledge/application/connectors.test.ts](apps/sim/lib/knowledge/application/connectors.test.ts)
- [apps/sim/lib/knowledge/application/connectors.ts](apps/sim/lib/knowledge/application/connectors.ts)
- [apps/sim/lib/knowledge/connectors/member-access.test.ts](apps/sim/lib/knowledge/connectors/member-access.test.ts)
- [apps/sim/lib/knowledge/connectors/member-access.ts](apps/sim/lib/knowledge/connectors/member-access.ts)
- [apps/sim/lib/knowledge/connectors/member-observations.test.ts](apps/sim/lib/knowledge/connectors/member-observations.test.ts)
- [apps/sim/lib/knowledge/connectors/member-observations.ts](apps/sim/lib/knowledge/connectors/member-observations.ts)
- [apps/sim/lib/knowledge/connectors/member-provisioning.test.ts](apps/sim/lib/knowledge/connectors/member-provisioning.test.ts)
- [apps/sim/lib/knowledge/connectors/member-sync-engine.ts](apps/sim/lib/knowledge/connectors/member-sync-engine.ts)
- [apps/sim/lib/knowledge/connectors/permission-config.server.ts](apps/sim/lib/knowledge/connectors/permission-config.server.ts)
- [apps/sim/lib/knowledge/connectors/reconciliation-window.ts](apps/sim/lib/knowledge/connectors/reconciliation-window.ts)
- [apps/sim/lib/knowledge/connectors/sync-content-pass.test.ts](apps/sim/lib/knowledge/connectors/sync-content-pass.test.ts)
- [apps/sim/lib/knowledge/connectors/sync-content-pass.ts](apps/sim/lib/knowledge/connectors/sync-content-pass.ts)
- [apps/sim/lib/knowledge/connectors/sync-engine.test.ts](apps/sim/lib/knowledge/connectors/sync-engine.test.ts)
- [apps/sim/lib/knowledge/connectors/sync-engine.ts](apps/sim/lib/knowledge/connectors/sync-engine.ts)
- [apps/sim/lib/knowledge/connectors/sync-persistence.test.ts](apps/sim/lib/knowledge/connectors/sync-persistence.test.ts)
- [apps/sim/lib/knowledge/connectors/sync-persistence.ts](apps/sim/lib/knowledge/connectors/sync-persistence.ts)
- [apps/sim/lib/knowledge/connectors/sync-primitives.ts](apps/sim/lib/knowledge/connectors/sync-primitives.ts)
- [apps/sim/lib/knowledge/documents/ocr-request-policy.ts](apps/sim/lib/knowledge/documents/ocr-request-policy.ts)
- [apps/sim/lib/knowledge/documents/pdf-ocr-chunking.ts](apps/sim/lib/knowledge/documents/pdf-ocr-chunking.ts)
- [apps/sim/lib/knowledge/orchestration/connector-access.ts](apps/sim/lib/knowledge/orchestration/connector-access.ts)
- [apps/sim/lib/knowledge/orchestration/connectors.test.ts](apps/sim/lib/knowledge/orchestration/connectors.test.ts)
- [apps/sim/lib/knowledge/orchestration/connectors.ts](apps/sim/lib/knowledge/orchestration/connectors.ts)
- [apps/sim/lib/sim-search/live/google-service.test.ts](apps/sim/lib/sim-search/live/google-service.test.ts)
- [apps/sim/lib/sim-search/live/google.ts](apps/sim/lib/sim-search/live/google.ts)
- [apps/sim/lib/sim-search/live/service-session.test.ts](apps/sim/lib/sim-search/live/service-session.test.ts)
- [apps/sim/scripts/test-search-discussions-live.ts](apps/sim/scripts/test-search-discussions-live.ts)
- [apps/sim/scripts/test-search-google-content-e2e.ts](apps/sim/scripts/test-search-google-content-e2e.ts)
- [packages/db/migrations/0326_enterprise_organization_search.sql](packages/db/migrations/0326_enterprise_organization_search.sql)
- [packages/db/migrations/0389_member_resurrection_cursor.sql](packages/db/migrations/0389_member_resurrection_cursor.sql)
- [packages/db/migrations/meta/0389_snapshot.json](packages/db/migrations/meta/0389_snapshot.json)
- [packages/testing/src/mocks/schema-tables.generated.ts](packages/testing/src/mocks/schema-tables.generated.ts)

</details>



## Purpose and Scope

This page documents the Sim Studio knowledge connector synchronization engine responsible for incremental and full synchronization passes of third-party knowledge sources such as Gmail, Google Drive, Slack, Confluence, SharePoint, and GitHub. It covers the detailed execution lifecycle, including lease acquisition, token resolution, sync passes (content and permission), error classification and handling, credential revocation, and database persistence rules that prevent unnecessary re-embedding of unchanged content.

Sources:
- `apps/sim/lib/knowledge/connectors/sync-engine.ts:1-181` ()
- `apps/sim/connectors/types.ts:1-62` ()

---

## Architecture and Data Flow

The connector sync engine runs in discrete, durable synchronization passes controlled by concurrency locks and retry policies. The data flow outlines these phases:

1. **Lease Acquisition:**  
   Each sync pass acquires a distributed sync lease lock to ensure exclusive control of the connector during synchronization, avoiding overlapping runs. This relies on sync lock utilities such as `createContentSyncLease`, `assertSyncLeaseHeldInTx`, and the `leaseTransaction` wrapper to enforce lease validity during database operations ([sync-lock.ts]()).

2. **Credential Resolution:**  
   Access tokens, either OAuth tokens, service account JWTs, or encrypted API keys, are resolved from stored credentials using `resolveConnectorAccessToken` and related methods. This step includes handling token refreshes and producing a synchronization context for the pass to consume. The engine supports admin, workspace, and member scopes with token delegation ([access-token.ts](), [credential-service.ts:131-184]()).

3. **Permission Mirroring / Directory Sync:**  
   For connectors requiring membership and access mirroring, `applySourceMirroredAcls` queries external directory groups and enumerates document ACLs to ensure an authoritative reflection of access control without content rehydration. This pass improves correctness for membership changes without triggering full content syncs ([sync-engine.ts:132-181]()).

4. **Content Sync Pass:**  
   The main content crawling pass uses `runConnectorContentPass` and related checkpointing facilities (`readListingCheckpoint`, `beginListingCheckpoint`) to incrementally list external documents, compare content hashes, and hydrate changed or new documents. Documents are queued and processed for embedding separately ([sync-content-pass.ts:93-179]()).

5. **Persistence and ACL Projection:**  
   Document ACLs and failures are stored using `persistDocumentAcls` and invariant enforcement functions like `restoreWorkspaceDocumentAcls` maintain workspace ACL consistency. These updates do not induce costly re-embedding if content hashes remain unchanged, preserving idempotency in the sync process ([sync-persistence.ts:65-161]()).

Together, these phases implement a robust incremental sync engine that is fault-tolerant, efficient, and precise in reflecting external content and access state.

Sources:
- `apps/sim/lib/knowledge/connectors/sync-engine.ts:1-181` ()
- `apps/sim/lib/knowledge/connectors/sync-content-pass.ts:93-179` ()
- `apps/sim/lib/knowledge/connectors/sync-persistence.ts:65-161` ()
- `apps/sim/lib/oauth/credential-service.ts:131-184` ()

---

## Connector Sync Execution Flow

### Connector Synchronization Execution Pipeline

```mermaid
graph TD
  Start["executeSync(connectorId, options) (sync-engine.ts)"]
  AcquireLock["createContentSyncLease() / assertSyncLeaseHeldInTx (sync-lock.ts)"]
  ResolveToken["resolveConnectorAccessToken() (access-token.ts)"]
  CheckStatus["connectorIsLive() / checkSyncTargetPresence()"]
  RunMode{"Sync Mode:\nFull / Incremental / Admin Sync"}
  MirrorAcls["applySourceMirroredAcls() (sync-engine.ts)"]
  ContentPass["runConnectorContentPass() (sync-content-pass.ts)"]
  Persist["persistDocumentAcls() & persistSourceDocumentFailures() (sync-persistence.ts)"]
  Complete["Release Lease & Update Sync Log (sync-engine.ts)"]

  Start --> AcquireLock --> ResolveToken --> CheckStatus --> RunMode
  RunMode -->|Admin Full Sync or Directory Pass| MirrorAcls
  MirrorAcls --> ContentPass
  RunMode -->|Content Sync Pass| ContentPass
  ContentPass --> Persist --> Complete
```

**Explanation:**

- Synchronization begins with `executeSync`, which tries to acquire a sync lease lock to ensure exclusive sync.
- Access tokens are resolved fresh; token validity and scope eligibility are verified.
- The connector's live status and sync targets are checked.
- Depending on sync mode and conditions, the system first runs a directory ACL mirroring pass (`applySourceMirroredAcls`) for admin connectors.
- Then, it performs a content synchronization pass (`runConnectorContentPass`) handling document listing and hydration.
- Final persistence of updated ACLs and failure logs happens via batch storage functions.
- Finally, locks are released and sync logs updated to mark completion or errors.

Sources:
- `apps/sim/lib/knowledge/connectors/sync-engine.ts:45-185` ()
- `apps/sim/lib/knowledge/connectors/sync-content-pass.ts:93-179` ()
- `apps/sim/lib/knowledge/connectors/sync-persistence.ts:65-161` ()

---

## Natural Language to Code Entity Space: Core Connectors & Sync Engine

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    NL_Gmail["Gmail Integration"]
    NL_Drive["Google Drive Integration"]
    NL_Slack["Slack Integration"]
    NL_Confluence["Confluence Integration"]
    NL_SharePoint["SharePoint Integration"]
    NL_GitHub["GitHub Integration"]
  end

  subgraph CodeEntitySpace
    CE_SyncEngine["executeSync() (sync-engine.ts)"]
    CE_ContentPass["runConnectorContentPass() (sync-content-pass.ts)"]
    CE_MirroredAcls["applySourceMirroredAcls() (sync-engine.ts)"]
    CE_Persistence["persistDocumentAcls() / restoreWorkspaceDocumentAcls() (sync-persistence.ts)"]
    CE_Registry["CONNECTOR_REGISTRY (registry.server.ts)"]
  end

  NL_Gmail -->|Connector Implementations| CE_Registry
  NL_Drive -->|Connector Implementations| CE_Registry
  NL_Slack -->|Connector Implementations| CE_Registry
  NL_Confluence -->|Connector Implementations| CE_Registry
  NL_SharePoint -->|Connector Implementations| CE_Registry
  NL_GitHub -->|Connector Implementations| CE_Registry

  CE_Registry --> CE_SyncEngine
  CE_SyncEngine --> CE_MirroredAcls
  CE_SyncEngine --> CE_ContentPass
  CE_ContentPass --> CE_Persistence
  CE_MirroredAcls --> CE_Persistence
```

This mappings show the relation of everyday service names integrated by Sim Studio with key code entities handling synchronization:
- The `CONNECTOR_REGISTRY` holds connector definitions and functionality per service.
- `executeSync()` in `sync-engine.ts` runs the orchestration pipeline.
- Permission mirroring and content passes run discrete sync phases.
- Persistence ensures stored document and ACL states remain consistent and efficient.

Sources:
- `apps/sim/lib/knowledge/connectors/sync-engine.ts:1-181` ()
- `apps/sim/lib/knowledge/connectors/sync-content-pass.ts:93-179` ()
- `apps/sim/lib/knowledge/connectors/sync-persistence.ts:65-161` ()

---

## Natural Language to Code Entity Space: Credentials & Error Handling

```mermaid
graph TD
  subgraph NaturalLanguageSpace
    NL_Auth["OAuth Credential Refresh & Resolution"]
    NL_Revocation["Token Revocation / Expiry Detection"]
    NL_Errors["Rate Limits & Transient Failures Handling"]
  end

  subgraph CodeEntitySpace
    CE_CredResolve["resolveConnectorAccessToken() / syncContextForToken() (access-token.ts)"]
    CE_OAuthService["resolveOAuthAccountId() (credential-service.ts)"]
    CE_TerminalErrors["isCredentialRevocationError() / markCredentialDead() (terminal-errors.ts)"]
    CE_RetryDelay["resolveDatabaseRetryDelayMs() (sync-database-retry.ts)"]
  end

  NL_Auth --> CE_CredResolve
  CE_CredResolve --> CE_OAuthService
  NL_Revocation --> CE_TerminalErrors
  NL_Errors --> CE_RetryDelay
```

Here we illustrate how credential management and error detection map to code entities:
- OAuth credentials are resolved and refreshed dynamically ensuring fresh tokens.
- Terminal errors such as revocation produce a permanent block on credential use.
- Transient failures (rate limits, DB deadlocks) trigger backoff via retry delay computations.

Sources:
- `apps/sim/lib/knowledge/connectors/access-token.ts` (implied)
- `apps/sim/lib/oauth/credential-service.ts:131-184` ()
- `apps/sim/lib/oauth/terminal-errors.ts:11-86` ()
- `apps/sim/lib/knowledge/connectors/sync-database-retry.ts` (implied)

---

## Sync Passes & Directory Synchronization

The sync engine separates its work into two major passes:

- **Content Sync Pass:**  
  Managed by `runConnectorContentPass`, this pass advances resumable checkpoints on external document listings. It processes document pages incrementally, using metadata and content hashes to decide between hydration, skipping, or deferred fetches. Sub-passes can perform specialized logic such as the Google company scheduler to partition work efficiently ([sync-content-pass.ts:97-180]()).

- **Permission Mirroring Pass:**  
  The `applySourceMirroredAcls` function performs an ACL-only crawl retrieving authoritative permission states from external directories. It fetches all known external document IDs, queries missing ACLs, processes group memberships, and persists ACL changes without re-embedding content. This pass ensures up-to-date access permissions reflect membership or sharing changes swiftly ([sync-engine.ts:132-181]()).

By running these passes distinctly, the system avoids overprocessing when only membership changes occur, improving sync performance and correctness.

Sources:
- `apps/sim/lib/knowledge/connectors/sync-engine.ts:132-181` ()
- `apps/sim/lib/knowledge/connectors/sync-content-pass.ts:93-179` ()

---

## Access Scoping & Credential Modes

Access to knowledge connectors and their synced data respects several scopes:

- **Admin Mode:**  
  Connectors configured with `adminCredentialType: 'service_account'` run with elevated credentials, enabling organization- or workspace-wide scope. These commonly run the permission mirroring pass and have broader directory visibility.

- **Workspace Mode:**  
  This restricts visibility to the workspace context. The system enforces a workspace ACL invariant that grants read access to all documents owned by the connector within the workspace, implemented in `restoreWorkspaceDocumentAcls`. Workspace connectors see a more confined data set.

- **API Key Mode:**  
  API key-based connectors store encrypted keys for access. These keys might be optional, allowing unauthenticated or public data access scenarios.

Credential resolution uses `resolveConnectorAccessToken` to return appropriate tokens scoped to the connector's mode. The sync engine consumes these tokens to authorize external API calls under correct scopes and access rights ([connectors/types.ts:13-62](), [sync-persistence.ts:45-89](), [credential-service.ts:131-184]()).

Sources:
- `apps/sim/connectors/types.ts:13-62` ()
- `apps/sim/lib/knowledge/connectors/sync-persistence.ts:45-89` ()
- `apps/sim/lib/oauth/credential-service.ts:131-184` ()

---

## Error Handling, Terminal Failures & Backoff

The synchronization engine includes sophisticated error classification and backoff:

- **Terminal Credential Revocations:**  
  Errors indicating revoked or invalid tokens (e.g., `invalid_grant`, `token_revoked`) are detected using `isCredentialRevocationError`. Upon detection, credentials are marked dead via `markCredentialDead` in Redis to disable futile retries until manual reauthorization happens ([terminal-errors.ts:11-86]()).

- **Transient Errors and Rate Limits:**  
  Rate limiting errors and transient database failures trigger controlled retry delays. The system applies exponential backoff with random jitter capped by `RATE_LIMIT_RETRY_JITTER_MAX_MS` to avoid sync storms. Retry delays are also computed for transient Postgres failures using `getTransientDatabaseFailure` and `resolveDatabaseRetryDelayMs` ([sync-engine.ts:1-112]()).

This approach protects system stability, respects third-party API quota policies, and ensures graceful recovery from failures.

Sources:
- `apps/sim/lib/knowledge/connectors/sync-engine.ts:1-112` ()
- `apps/sim/lib/oauth/terminal-errors.ts:11-86` ()

---

## Persistence & State Invariants

The persistence layer ensures efficient document and ACL state updates:

- **Idempotency in ACL Updates:**  
  The method `persistDocumentAcls` stores permissions-only changes by refreshing evidence timestamps and ACL arrays without updating document content hashes. This prevents triggering re-indexing unnecessarily and retains performance while keeping access correct ([sync-persistence.ts:111-161]()).

- **Workspace ACL Invariant:**  
  `restoreWorkspaceDocumentAcls` enforces that workspace-scoped connectors always grant the workspace read access to all their documents. It uses paged updates with timestamps and lease validation to rewrite ACLs in bounded transactions ([sync-persistence.ts:65-89]()).

Together, these invariants maintain consistency and correctness of access control while optimizing throughput.

Sources:
- `apps/sim/lib/knowledge/connectors/sync-persistence.ts:65-161` ()

---

# Summary

Sim Studio's knowledge connectors and sync subsystem provides a robust, scalable framework for integrating a wide range of third-party knowledge sources. The sync engine manages concurrent sync leases, resolves scoped tokens, orchestrates multiple passes for content and permission sync, applies careful error handling with backoff, and applies strict persistence invariants to minimize unnecessary work.

This modular, secure, and efficient design allows integration with services like Gmail, Drive, Slack, Confluence, SharePoint, and GitHub to keep knowledge bases up-to-date with minimal latency and maximal correctness.

# End of Page

---

