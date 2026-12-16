<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Provider Normalization · fetched 2026-11-19 -->

# Provider Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/max-lines-baseline.txt](config/max-lines-baseline.txt)
- [docs/reference/prompt-caching.md](docs/reference/prompt-caching.md)
- [extensions/anthropic/index.test.ts](extensions/anthropic/index.test.ts)
- [extensions/openai/image-generation-provider.test.ts](extensions/openai/image-generation-provider.test.ts)
- [extensions/openai/openai-provider.test.ts](extensions/openai/openai-provider.test.ts)
- [extensions/qa-lab/src/agentic-parity-report-test-helpers.ts](extensions/qa-lab/src/agentic-parity-report-test-helpers.ts)
- [scripts/perf/catalog-retained-data-measure.ts](scripts/perf/catalog-retained-data-measure.ts)
- [scripts/perf/catalog-static-preparation-measure.ts](scripts/perf/catalog-static-preparation-measure.ts)
- [scripts/perf/catalog-worker-retention-measure.ts](scripts/perf/catalog-worker-retention-measure.ts)
- [scripts/perf/config-schema-retention-measure.ts](scripts/perf/config-schema-retention-measure.ts)
- [scripts/perf/prompt-cache-facts-measure.ts](scripts/perf/prompt-cache-facts-measure.ts)
- [scripts/perf/prompt-cache-history-measure.ts](scripts/perf/prompt-cache-history-measure.ts)
- [scripts/perf/provider-prompt-worker-bytes-measure.mjs](scripts/perf/provider-prompt-worker-bytes-measure.mjs)
- [scripts/perf/session-prompt-begin-measure.ts](scripts/perf/session-prompt-begin-measure.ts)
- [scripts/perf/session-tool-pin-measure.ts](scripts/perf/session-tool-pin-measure.ts)
- [scripts/perf/session-tool-surface-measure.ts](scripts/perf/session-tool-surface-measure.ts)
- [scripts/perf/system-prompt-persist-measure.ts](scripts/perf/system-prompt-persist-measure.ts)
- [scripts/perf/system-prompt-pool-retention.ts](scripts/perf/system-prompt-pool-retention.ts)
- [scripts/perf/transcript-json-array-measure.mjs](scripts/perf/transcript-json-array-measure.mjs)
- [src/agents/agent-auth-discovery.ts](src/agents/agent-auth-discovery.ts)
- [src/agents/agent-model-discovery.auth.test.ts](src/agents/agent-model-discovery.auth.test.ts)
- [src/agents/auth-profiles/order.ts](src/agents/auth-profiles/order.ts)
- [src/agents/cli-executable-identity.test.ts](src/agents/cli-executable-identity.test.ts)
- [src/agents/decision-inference.liquid-ai.integration.test.ts](src/agents/decision-inference.liquid-ai.integration.test.ts)
- [src/agents/decision-inference.openrouter.live.test.ts](src/agents/decision-inference.openrouter.live.test.ts)
- [src/agents/embedded-agent-runner/model.compat.ts](src/agents/embedded-agent-runner/model.compat.ts)
- [src/agents/embedded-agent-runner/model.configured-catalog-index.test.ts](src/agents/embedded-agent-runner/model.configured-catalog-index.test.ts)
- [src/agents/embedded-agent-runner/model.configured-overrides.ts](src/agents/embedded-agent-runner/model.configured-overrides.ts)
- [src/agents/embedded-agent-runner/model.registry-resolution.ts](src/agents/embedded-agent-runner/model.registry-resolution.ts)
- [src/agents/embedded-agent-runner/prompt-cache-facts.ts](src/agents/embedded-agent-runner/prompt-cache-facts.ts)
- [src/agents/embedded-agent-runner/prompt-cache-history.ts](src/agents/embedded-agent-runner/prompt-cache-history.ts)
- [src/agents/embedded-agent-runner/prompt-cache-observability.history.test.ts](src/agents/embedded-agent-runner/prompt-cache-observability.history.test.ts)
- [src/agents/embedded-agent-runner/prompt-cache-observability.test.ts](src/agents/embedded-agent-runner/prompt-cache-observability.test.ts)
- [src/agents/embedded-agent-runner/prompt-cache-observability.ts](src/agents/embedded-agent-runner/prompt-cache-observability.ts)
- [src/agents/embedded-agent-runner/prompt-cache-request-observer.test.ts](src/agents/embedded-agent-runner/prompt-cache-request-observer.test.ts)
- [src/agents/embedded-agent-runner/provider-prompt-state.test.ts](src/agents/embedded-agent-runner/provider-prompt-state.test.ts)
- [src/agents/embedded-agent-runner/provider-prompt-state.ts](src/agents/embedded-agent-runner/provider-prompt-state.ts)
- [src/agents/embedded-agent-runner/run/attempt-prompt-submit.foreground.test.ts](src/agents/embedded-agent-runner/run/attempt-prompt-submit.foreground.test.ts)
- [src/agents/embedded-agent-runner/run/attempt-session-runtime-prepare.test.ts](src/agents/embedded-agent-runner/run/attempt-session-runtime-prepare.test.ts)
- [src/agents/embedded-agent-runner/run/attempt-session-runtime-prepare.ts](src/agents/embedded-agent-runner/run/attempt-session-runtime-prepare.ts)
- [src/agents/embedded-agent-runner/sandbox-skills.test.ts](src/agents/embedded-agent-runner/sandbox-skills.test.ts)
- [src/agents/embedded-agent-runner/session-prompt-state.test.ts](src/agents/embedded-agent-runner/session-prompt-state.test.ts)
- [src/agents/embedded-agent-runner/session-prompt-state.ts](src/agents/embedded-agent-runner/session-prompt-state.ts)
- [src/agents/harness/model-catalog.ts](src/agents/harness/model-catalog.ts)
- [src/agents/model-auth-env-vars.ts](src/agents/model-auth-env-vars.ts)
- [src/agents/model-auth-provider.ts](src/agents/model-auth-provider.ts)
- [src/agents/model-auth-runtime-shared.ts](src/agents/model-auth-runtime-shared.ts)
- [src/agents/model-auth.plugin-scope.test.ts](src/agents/model-auth.plugin-scope.test.ts)
- [src/agents/model-auth.profiles.test.ts](src/agents/model-auth.profiles.test.ts)
- [src/agents/model-auth.synthetic-fail-closed.test.ts](src/agents/model-auth.synthetic-fail-closed.test.ts)
- [src/agents/models-config.providers.implicit.discovery-scope.test.ts](src/agents/models-config.providers.implicit.discovery-scope.test.ts)
- [src/agents/models-config.providers.implicit.outcomes.test.ts](src/agents/models-config.providers.implicit.outcomes.test.ts)
- [src/agents/models-config.providers.implicit.ts](src/agents/models-config.providers.implicit.ts)
- [src/agents/prepared-model-catalog-fingerprints.import-boundary.test.ts](src/agents/prepared-model-catalog-fingerprints.import-boundary.test.ts)
- [src/agents/prepared-model-catalog-retained-data.test.ts](src/agents/prepared-model-catalog-retained-data.test.ts)
- [src/agents/prepared-model-catalog-retained-data.ts](src/agents/prepared-model-catalog-retained-data.ts)
- [src/agents/prepared-model-catalog-worker.heap.integration.test.ts](src/agents/prepared-model-catalog-worker.heap.integration.test.ts)
- [src/agents/prepared-model-catalog-worker.metadata.integration.test.ts](src/agents/prepared-model-catalog-worker.metadata.integration.test.ts)
- [src/agents/prepared-model-catalog.worker.ts](src/agents/prepared-model-catalog.worker.ts)
- [src/agents/prepared-model-runtime-admission-errors.ts](src/agents/prepared-model-runtime-admission-errors.ts)
- [src/agents/prepared-model-runtime.catalog-contract.ts](src/agents/prepared-model-runtime.catalog-contract.ts)
- [src/agents/prepared-model-runtime.configured-catalog.test.ts](src/agents/prepared-model-runtime.configured-catalog.test.ts)
- [src/agents/prepared-model-runtime.configured-catalog.ts](src/agents/prepared-model-runtime.configured-catalog.ts)
- [src/agents/prepared-model-runtime.configured-completion.ts](src/agents/prepared-model-runtime.configured-completion.ts)
- [src/agents/prepared-model-runtime.errors.ts](src/agents/prepared-model-runtime.errors.ts)
- [src/agents/prepared-model-runtime.full-catalog.ts](src/agents/prepared-model-runtime.full-catalog.ts)
- [src/agents/provider-failure-isolation.ts](src/agents/provider-failure-isolation.ts)
- [src/agents/sessions/auth-storage.ts](src/agents/sessions/auth-storage.ts)
- [src/agents/sessions/system-prompt-pool.retention.test-support.ts](src/agents/sessions/system-prompt-pool.retention.test-support.ts)
- [src/agents/sessions/system-prompt-pool.ts](src/agents/sessions/system-prompt-pool.ts)
- [src/commands/doctor-install.test.ts](src/commands/doctor-install.test.ts)
- [src/commands/export-trajectory.test.ts](src/commands/export-trajectory.test.ts)
- [src/config/schema.test.ts](src/config/schema.test.ts)
- [src/config/schema.tiers.test.ts](src/config/schema.tiers.test.ts)
- [src/config/schema.ts](src/config/schema.ts)
- [src/config/sessions/transcript-json.test.ts](src/config/sessions/transcript-json.test.ts)
- [src/config/sessions/transcript-json.ts](src/config/sessions/transcript-json.ts)
- [src/config/zod-schema.agent-runtime.ts](src/config/zod-schema.agent-runtime.ts)
- [src/gateway/config-reload.operation-policy.test.ts](src/gateway/config-reload.operation-policy.test.ts)
- [src/gateway/server-methods/models-runtime.fixtures.test-support.ts](src/gateway/server-methods/models-runtime.fixtures.test-support.ts)
- [src/gateway/server-methods/models.test.ts](src/gateway/server-methods/models.test.ts)
- [src/plugin-sdk/provider-catalog-live-acquisition.internal.ts](src/plugin-sdk/provider-catalog-live-acquisition.internal.ts)
- [src/plugin-sdk/provider-catalog-live-runtime.test.ts](src/plugin-sdk/provider-catalog-live-runtime.test.ts)
- [src/plugin-sdk/provider-catalog-live-upstream.test.ts](src/plugin-sdk/provider-catalog-live-upstream.test.ts)
- [src/plugin-sdk/provider-catalog-shared.refresh.test.ts](src/plugin-sdk/provider-catalog-shared.refresh.test.ts)
- [src/plugins/provider-catalog-augment.test.ts](src/plugins/provider-catalog-augment.test.ts)
- [src/plugins/provider-catalog-augment.ts](src/plugins/provider-catalog-augment.ts)
- [src/plugins/provider-catalog-expiry.ts](src/plugins/provider-catalog-expiry.ts)
- [src/plugins/provider-discovery.catalog-copy-work.test.ts](src/plugins/provider-discovery.catalog-copy-work.test.ts)
- [src/plugins/provider-discovery.ts](src/plugins/provider-discovery.ts)
- [src/plugins/provider-live-catalog-cache.ts](src/plugins/provider-live-catalog-cache.ts)
- [src/plugins/registry-registrars-network.ts](src/plugins/registry-registrars-network.ts)
- [src/state/openclaw-state-worker-error-identity.ts](src/state/openclaw-state-worker-error-identity.ts)

</details>



This page explains provider normalization, implicit provider resolution, `models.json` synchronization, and the model catalog worker within OpenClaw. Provider normalization ensures that model provider definitions from various configuration files, environment variables, and active plugins are transformed into a canonical format required by the Agent Runtime and Gateway components [src/agents/model-catalog-decisions.ts:82-94]().

---

## Normalization Pipeline Overview

The normalization process occurs in two primary stages: explicit normalization of configured providers and discovery of implicit providers based on the environment and authentication profiles. This pipeline is critical for the execution pipeline to resolve specific model capabilities and transport settings [src/agents/prepared-model-catalog.worker.ts:35-62]().

### Provider Discovery and Flow
The following diagram illustrates the flow from configuration sources through normalization logic to the final model catalog runtime artifacts, bridging human-facing concepts to code entities.

Title: "Provider Normalization and Discovery Data Flow"
```mermaid
graph TB
    subgraph "Natural_Language_Space"["Natural Language Space"]
        UserConfiguration["User Configuration"]
        EnvironmentDiscovery["Environment Discovery"]
        PluginExtensions["Plugin Extensions"]
    end

    subgraph "Code_Entity_Space"["Code Entity Space"]
        OpenClawConfig["OpenClawConfig"]
        resolveModelsListView["resolveModelsListView()"]
        normalizeProviderId["normalizeProviderId()"]
        buildPublicModelProjection["buildPublicModelProjection()"]
        loadGatewayModelCatalogSnapshot["loadGatewayModelCatalogSnapshot()"]
        PreparedModelRuntimeCatalogAccess["PreparedModelRuntimeCatalogAccess"]
        createPreparedModelCatalogProviderNormalizer["createPreparedModelCatalogProviderNormalizer()"]
    end

    UserConfiguration -- "models.providers" --> OpenClawConfig
    OpenClawConfig -- "explicit config" --> createPreparedModelCatalogProviderNormalizer
    EnvironmentDiscovery -- "process.env" --> resolveModelsListView
    PluginExtensions -- "manifest discovery" --> loadGatewayModelCatalogSnapshot
    createPreparedModelCatalogProviderNormalizer -- "registry sync" --> ModelsJSON["models.json"]
    loadGatewayModelCatalogSnapshot -- "snapshot projection" --> buildPublicModelProjection
    buildPublicModelProjection -- "access" --> PreparedModelRuntimeCatalogAccess
```
Sources: [src/agents/prepared-model-catalog.worker.ts:35-62](), [src/agents/model-catalog-decisions.ts:82-94]()

---

## Stage 1: Explicit Provider Normalization

Normalization ensures that manually entered settings in configuration files are sanitized and compatible with underlying AI libraries and runtime requirements.

### Key Normalization Steps
1. **Provider ID Normalization**: `normalizeProviderId` transforms raw provider names into canonical slugs for routing and credential lookup [src/agents/prepared-model-catalog.worker.ts:3-3](). The `createPreparedModelCatalogProviderNormalizer` function is used to create a normalizer instance based on plugin metadata and configuration.
2. **Configured Model Refs**: Model references specified under agent configurations are parsed and normalized against active provider metadata using `collectConfiguredModelRefs` [scripts/perf/catalog-worker-retention-measure.ts:35-36]().
3. **Prepared Runtime Selection**: Model selections are mapped to specific harness plugins and provider catalogs during the initialization phase [src/agents/model-catalog-decisions.ts:1-3]().

Sources: [src/agents/prepared-model-catalog.worker.ts:3-3](), [scripts/perf/catalog-worker-retention-measure.ts:35-36](), [src/agents/model-catalog-decisions.ts:1-3]()

---

## Stage 2: Implicit Provider Discovery

Implicit discovery allows OpenClaw to support providers available via the environment, active authentication profiles, or specialized SDK harnesses without requiring explicit configuration stanzas [src/agents/prepared-model-catalog.worker.ts:35-38]().

### Discovery Logic
The system uses a combination of environment variable checks and plugin-specific resolution to auto-register providers:
*   **Ambient Credentials**: Environment scanning and credential store queries locate available API keys via `resolveAmbientAgentCredentialsForDiscovery` [src/agents/prepared-model-catalog.worker.ts:45-45]().
*   **Model Discovery**: Captured source discovery populates missing provider definitions using discovered endpoints via `prepareImplicitProviderStaticCatalog` [src/agents/prepared-model-catalog.worker.ts:62-62]().
*   **Implicit Scopes**: Discovery scope resolution (`resolveImplicitProviderDiscoveryScope`) determines which unconfigured providers should be probed during startup based on the current configuration and environment [src/agents/prepared-model-catalog.worker.ts:61-61]().

Sources: [src/agents/prepared-model-catalog.worker.ts:45-62]()

---

## Model Catalog Worker & PMR Synchronization

OpenClaw uses a background worker model (`PreparedModelCatalogWorker`) to execute complete model-catalog discovery outside the main Gateway event loop, preventing blocking under load [src/agents/prepared-model-catalog.worker.ts:1-10]().

### Worker Architecture and Data Flow

Title: "Model Catalog Worker Architecture and Execution Flow"
```mermaid
graph TB
    subgraph "Natural_Language_Space"["Natural Language Space"]
        GatewayStartup["Gateway Startup Request"]
        WorkerThread["Background Worker Thread"]
        SecretResolution["Secret & Auth Resolution"]
    end

    subgraph "Code_Entity_Space"["Code Entity Space"]
        createPreparedModelCatalogWorker["createPreparedModelCatalogWorker()"]
        PreparedModelCatalogWorkerInput["PreparedModelCatalogWorkerInput"]
        serveWorkerTasks["serveWorkerTasks()"]
        ensureOpenClawModelsJson["ensureOpenClawModelsJson()"]
        ModelCatalogSnapshot["ModelCatalogSnapshot"]
        PreparedModelRuntimeCatalogAccess["PreparedModelRuntimeCatalogAccess"]
        CatalogWorkerTaskPool["CatalogWorkerTaskPool"]
    end

    GatewayStartup -- "triggers" --> createPreparedModelCatalogWorker
    createPreparedModelCatalogWorker -- "payload" --> PreparedModelCatalogWorkerInput
    PreparedModelCatalogWorkerInput -- "dispatches to pool" --> CatalogWorkerTaskPool
    CatalogWorkerTaskPool -- "spawns" --> WorkerThread
    WorkerThread -- "executes" --> serveWorkerTasks
    serveWorkerTasks -- "synchronizes" --> ensureOpenClawModelsJson
    serveWorkerTasks -- "returns" --> ModelCatalogSnapshot
    ModelCatalogSnapshot -- "accessed by" --> PreparedModelRuntimeCatalogAccess
```
Sources: [src/agents/prepared-model-catalog.worker.ts:1-10](), [src/agents/prepared-model-catalog.worker.ts:35-41]()

### Synchronization Lifecycle
1.  **Request Packaging**: The worker harness packages configuration resolution facts, auth stores, and plugin snapshots into an immutable payload (`PreparedModelCatalogWorkerInput`) [src/agents/prepared-model-catalog.worker.ts:35-41]().
2.  **Serialized Execution**: The worker pool manages worker threads, bounding heap growth and ensuring event loop responsiveness during heavy model resolution phases via `serveWorkerTasks` [src/agents/prepared-model-catalog.worker.ts:10-10]().
3.  **Artifact Sync**: Discovered and normalized catalogs synchronize to runtime model storage structures within the respective agent and worker scopes.

Sources: [src/agents/prepared-model-catalog.worker.ts:10-41]()

---

