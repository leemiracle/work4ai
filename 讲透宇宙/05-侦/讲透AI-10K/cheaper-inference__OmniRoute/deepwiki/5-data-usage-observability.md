<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 5 Data, Usage & Observability · fetched 2026-11-19 -->

# Data, Usage & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/fixes/19131-xkiro-free-token-usage.md](changelog.d/fixes/19131-xkiro-free-token-usage.md)
- [changelog.d/fixes/19237-runner-signal-test-detection.md](changelog.d/fixes/19237-runner-signal-test-detection.md)
- [changelog.d/fixes/19463-call-log-artifact-disk-floor.md](changelog.d/fixes/19463-call-log-artifact-disk-floor.md)
- [changelog.d/fixes/19501-analytics-long-context-aggregate.md](changelog.d/fixes/19501-analytics-long-context-aggregate.md)
- [changelog.d/maintenance/19463-team-usage-pricing-memo.md](changelog.d/maintenance/19463-team-usage-pricing-memo.md)
- [open-sse/services/errorClassifier.ts](open-sse/services/errorClassifier.ts)
- [open-sse/services/quotaTrackersBatch.ts](open-sse/services/quotaTrackersBatch.ts)
- [open-sse/services/usage.ts](open-sse/services/usage.ts)
- [open-sse/services/usage/fetcherProviders.ts](open-sse/services/usage/fetcherProviders.ts)
- [open-sse/services/usage/supportedProviders.ts](open-sse/services/usage/supportedProviders.ts)
- [open-sse/services/usage/xkiro.ts](open-sse/services/usage/xkiro.ts)
- [open-sse/utils/requestLogger.ts](open-sse/utils/requestLogger.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCard.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCard.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCardGrid.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/QuotaCardGrid.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/constants.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/constants.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/parts/QuotaCardExpanded.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/parts/QuotaCardExpanded.tsx)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/quotaParsing.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/useCodexResetCreditRedemption.ts](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/useCodexResetCreditRedemption.ts)
- [src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx](src/app/(dashboard)/dashboard/usage/components/ProviderLimits/utils.tsx)
- [src/app/api/usage/codex-reset-credit/route.ts](src/app/api/usage/codex-reset-credit/route.ts)
- [src/lib/db/core.ts](src/lib/db/core.ts)
- [src/lib/db/migrationRunner.ts](src/lib/db/migrationRunner.ts)
- [src/lib/db/providerLimits.ts](src/lib/db/providerLimits.ts)
- [src/lib/logEnv.ts](src/lib/logEnv.ts)
- [src/lib/logPayloads.ts](src/lib/logPayloads.ts)
- [src/lib/usage/analyticsPricing.ts](src/lib/usage/analyticsPricing.ts)
- [src/lib/usage/callLogArtifacts.ts](src/lib/usage/callLogArtifacts.ts)
- [src/lib/usage/costCalculator.ts](src/lib/usage/costCalculator.ts)
- [src/lib/usage/fetcher.ts](src/lib/usage/fetcher.ts)
- [src/lib/usage/providerLimits.ts](src/lib/usage/providerLimits.ts)
- [src/lib/usage/providerLimitsCache.ts](src/lib/usage/providerLimitsCache.ts)
- [src/lib/usage/teamUsageLimits.ts](src/lib/usage/teamUsageLimits.ts)
- [src/shared/utils/testProcess.ts](src/shared/utils/testProcess.ts)
- [src/sse/services/authTerminalStatus.ts](src/sse/services/authTerminalStatus.ts)
- [tests/unit/bailian-quota-fetcher.test.ts](tests/unit/bailian-quota-fetcher.test.ts)
- [tests/unit/call-log-artifact-disk-floor.test.ts](tests/unit/call-log-artifact-disk-floor.test.ts)
- [tests/unit/call-log-cap.test.ts](tests/unit/call-log-cap.test.ts)
- [tests/unit/claude-fable-usage.test.ts](tests/unit/claude-fable-usage.test.ts)
- [tests/unit/db-fresh-setup-9934.test.ts](tests/unit/db-fresh-setup-9934.test.ts)
- [tests/unit/db-health-startup-deferred-flag-13717.test.ts](tests/unit/db-health-startup-deferred-flag-13717.test.ts)
- [tests/unit/db-migration-missing-physical-schema.test.ts](tests/unit/db-migration-missing-physical-schema.test.ts)
- [tests/unit/db-migration-runner.test.ts](tests/unit/db-migration-runner.test.ts)
- [tests/unit/db-pre-write-snapshot-before-combo-delete.test.ts](tests/unit/db-pre-write-snapshot-before-combo-delete.test.ts)
- [tests/unit/db-pre-write-snapshot-before-mutation.test.ts](tests/unit/db-pre-write-snapshot-before-mutation.test.ts)
- [tests/unit/db-settings-routes-await-pre-write-snapshot.test.ts](tests/unit/db-settings-routes-await-pre-write-snapshot.test.ts)
- [tests/unit/error-classifier.test.ts](tests/unit/error-classifier.test.ts)
- [tests/unit/errorClassifier-noauth-403-6315.test.ts](tests/unit/errorClassifier-noauth-403-6315.test.ts)
- [tests/unit/fable-quota-rendering.test.tsx](tests/unit/fable-quota-rendering.test.tsx)
- [tests/unit/fixtures/provider-connection-test-error-boundaries.fixture.ts](tests/unit/fixtures/provider-connection-test-error-boundaries.fixture.ts)
- [tests/unit/migration-safety-abort-6260.test.ts](tests/unit/migration-safety-abort-6260.test.ts)
- [tests/unit/model-not-found-must-not-poison-credential.test.ts](tests/unit/model-not-found-must-not-poison-credential.test.ts)
- [tests/unit/provider-limits-recovery.test.ts](tests/unit/provider-limits-recovery.test.ts)
- [tests/unit/provider-limits-ui.test.ts](tests/unit/provider-limits-ui.test.ts)
- [tests/unit/quota-availability-integration.test.tsx](tests/unit/quota-availability-integration.test.tsx)
- [tests/unit/quota-card-expanded-loading-placeholder.test.ts](tests/unit/quota-card-expanded-loading-placeholder.test.ts)
- [tests/unit/quota-card-grid-horizontal-layout.test.ts](tests/unit/quota-card-grid-horizontal-layout.test.ts)
- [tests/unit/quota-card-grid-mobile-7072.test.ts](tests/unit/quota-card-grid-mobile-7072.test.ts)
- [tests/unit/quota-upstream-layouts.test.tsx](tests/unit/quota-upstream-layouts.test.tsx)
- [tests/unit/request-log-payloads.test.ts](tests/unit/request-log-payloads.test.ts)
- [tests/unit/request-logger-bounded-clone.test.ts](tests/unit/request-logger-bounded-clone.test.ts)
- [tests/unit/request-logger-header-mask-apikey-13273.test.ts](tests/unit/request-logger-header-mask-apikey-13273.test.ts)
- [tests/unit/test-process-detection.test.ts](tests/unit/test-process-detection.test.ts)
- [tests/unit/usage-analytics-long-context-cost.test.ts](tests/unit/usage-analytics-long-context-cost.test.ts)
- [tests/unit/usage-service-hardening.test.ts](tests/unit/usage-service-hardening.test.ts)
- [tests/unit/usage/xkiro-usage.test.ts](tests/unit/usage/xkiro-usage.test.ts)

</details>



## Purpose and scope

This page outlines how OmniRoute persists application data, gathers provider usage and quota information, and captures request details for inspection and analytics. It is a parent page: follow the child pages for implementation details. [src/lib/db/core.ts:1-5]()

Sources: `src/lib/db/core.ts`

## Database Layer & Migrations

OmniRoute’s database infrastructure is centered on `src/lib/db/core.ts`, which imports the SQLite driver factory, migration runner, health checks, backup support, and database helpers. In local operation, the database file is named `storage.sqlite`; the core also defines a backups directory and identifies tables whose state is important to preserve. [src/lib/db/core.ts:1-5]()[src/lib/db/core.ts:7-24]()[src/lib/db/core.ts:118-160]()

Schema changes are handled by `runMigrations` in `src/lib/db/migrationRunner.ts`. Its documented model is numbered SQL migrations tracked in a migration table, applied sequentially and transactionally, with safeguards including pre-migration backups and a check for an unexpectedly large number of pending migrations. For details, see [Database Layer & Migrations](#5.1). [src/lib/db/migrationRunner.ts:1-15]()

Sources: `src/lib/db/core.ts`, `src/lib/db/migrationRunner.ts`

### Database Core & Migration Flow

This overview connects the database startup and migration concepts to their code entities. It is a high-level map, not a complete account of every initialization step. [src/lib/db/core.ts:18-24]()[src/lib/db/core.ts:118-124]()[src/lib/db/migrationRunner.ts:1-15]()[src/lib/db/migrationRunner.ts:170-180]()

```mermaid
flowchart TD
    Startup["Database infrastructure"]
    Core["src/lib/db/core.ts"]
    DataPath["resolveWritableDataDir"]
    SqliteFile["SQLITE_FILE: storage.sqlite"]
    Driver["src/lib/db/adapters/driverFactory"]
    Migrations["runMigrations"]
    Runner["src/lib/db/migrationRunner.ts"]
    Ledger["_omniroute_migrations"]
    Backup["createPreMigrationBackup"]
    Health["runDbHealthCheck"]
    Startup --> Core
    Core --> DataPath
    DataPath --> SqliteFile
    Core --> Driver
    Core --> Migrations
    Migrations --> Runner
    Runner --> Ledger
    Runner --> Backup
    Core --> Health
```

Sources: `src/lib/db/core.ts`, `src/lib/db/migrationRunner.ts`

For details, see [Database Layer & Migrations](#5.1).

## Usage Tracking, Cost & Quotas

Provider usage collection is exposed through `getUsageForProvider` in `open-sse/services/usage.ts`. That module acts as a dispatcher: it selects provider-specific fetchers and shapes connection data for them. The separate `src/lib/usage/providerLimits.ts` module coordinates provider-limit fetching and persistence, including access to the provider-limits cache and usage events. [open-sse/services/usage.ts:1-10]()[open-sse/services/usage.ts:116-137]()[src/lib/usage/providerLimits.ts:10-27]()[src/lib/usage/providerLimits.ts:41-60]()

Cost calculation is separated from database access: `src/lib/usage/costCalculator.ts` describes itself as a pure calculator that uses locally sourced pricing, and includes lookup support for exact provider-reported costs as well as pricing-based calculations. The Provider Limits dashboard presents quota information and requests data through `/api/usage/${connectionId}`. For details, see [Usage Tracking, Cost & Quotas](#5.2). [src/lib/usage/costCalculator.ts:1-8]()[src/lib/usage/costCalculator.ts:96-112]()[src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:146-159]()

Sources: `open-sse/services/usage.ts`, `src/lib/usage/providerLimits.ts`, `src/lib/usage/costCalculator.ts`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx`

### Provider Usage and Quota Flow

This diagram links the provider-usage concepts to the dispatcher, persistence/cache coordination, and dashboard request entry point. It does not imply that every provider uses the same upstream usage format. [open-sse/services/usage.ts:1-10]()[open-sse/services/usage.ts:129-146]()[src/lib/usage/providerLimits.ts:18-27]()[src/lib/usage/providerLimits.ts:41-60]()[src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx:146-159]()

```mermaid
flowchart LR
    Dashboard["Provider Limits dashboard"]
    Request["requestQuota"]
    Api["/api/usage/{connectionId}"]
    Limits["src/lib/usage/providerLimits.ts"]
    Fetch["getUsageForProvider"]
    Dispatcher["open-sse/services/usage.ts"]
    Provider["provider-specific usage fetcher"]
    Cache["getProviderLimitsCache"]
    Events["onUsageRecorded"]
    Dashboard --> Request
    Request --> Api
    Api --> Limits
    Limits --> Fetch
    Fetch --> Dispatcher
    Dispatcher --> Provider
    Limits --> Cache
    Limits --> Events
```

Sources: `open-sse/services/usage.ts`, `src/lib/usage/providerLimits.ts`, `src/app/(dashboard)/dashboard/usage/components/ProviderLimits/index.tsx`

For details, see [Usage Tracking, Cost & Quotas](#5.2).

## Logging, Request Inspector & Analytics

Request observability includes pipeline payload capture in `open-sse/utils/requestLogger.ts`. Its payload shape can represent route decisions, client and provider requests and responses, errors, tool-loop data, and stream chunks. The logger masks sensitive headers and redacts secrets in captured URLs before they are persisted. [open-sse/utils/requestLogger.ts:20-34]()[open-sse/utils/requestLogger.ts:92-147]()[open-sse/utils/requestLogger.ts:150-159]()

Detailed call-log payloads can be stored as filesystem artifacts managed by `src/lib/usage/callLogArtifacts.ts`; artifacts have a summary and may include request, response, error, and pipeline data. The artifact layer applies private file permissions and defines a size limit, helping bound and protect detailed records. For details, see [Logging, Request Inspector & Analytics](#5.3). [src/lib/usage/callLogArtifacts.ts:21-38]()[src/lib/usage/callLogArtifacts.ts:94-132]()

Sources: `open-sse/utils/requestLogger.ts`, `src/lib/usage/callLogArtifacts.ts`

### Request Capture and Artifact Flow

This diagram connects request-pipeline concepts to the logger’s payload model and the filesystem artifact layer. It shows the relationship between these components, not every call site or dashboard pathway. [open-sse/utils/requestLogger.ts:20-34]()[open-sse/utils/requestLogger.ts:36-61]()[src/lib/usage/callLogArtifacts.ts:94-132]()

```mermaid
flowchart LR
    Request["API request"]
    Logger["RequestLogger"]
    Payloads["RequestPipelinePayloads"]
    Route["routeDecision"]
    Provider["providerRequest and providerResponse"]
    Client["clientRawRequest and clientResponse"]
    Error["error"]
    Chunks["streamChunks"]
    Artifacts["src/lib/usage/callLogArtifacts.ts"]
    Artifact["CallLogArtifact"]
    Request --> Logger
    Logger --> Payloads
    Payloads --> Route
    Payloads --> Provider
    Payloads --> Client
    Payloads --> Error
    Payloads --> Chunks
    Payloads --> Artifacts
    Artifacts --> Artifact
```

Sources: `open-sse/utils/requestLogger.ts`, `src/lib/usage/callLogArtifacts.ts`

For details, see [Logging, Request Inspector & Analytics](#5.3)

---

