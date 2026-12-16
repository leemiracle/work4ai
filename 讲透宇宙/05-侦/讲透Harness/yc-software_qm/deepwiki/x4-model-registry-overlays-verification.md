<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · extra page Model Registry, Overlays & Verification · fetched 2026-11-13 -->

# Model Registry, Overlays & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-model-verification.md](docs/admin-model-verification.md)
- [plugins/admin/src/index.ts](plugins/admin/src/index.ts)
- [plugins/admin/test/onboarding-view.test.ts](plugins/admin/test/onboarding-view.test.ts)
- [src/api/routes/admin/model-registry.ts](src/api/routes/admin/model-registry.ts)
- [src/model/model-lookup.ts](src/model/model-lookup.ts)
- [src/model/model-overlay-store.ts](src/model/model-overlay-store.ts)
- [src/model/model-verification.ts](src/model/model-verification.ts)
- [src/model/pi-models.ts](src/model/pi-models.ts)
- [test/admin-model-lookup.test.ts](test/admin-model-lookup.test.ts)
- [test/model-overlay-postgres.test.ts](test/model-overlay-postgres.test.ts)
- [test/model-overlay.test.ts](test/model-overlay.test.ts)
- [test/model-verification.test.ts](test/model-verification.test.ts)
- [test/native-provider-clients.test.ts](test/native-provider-clients.test.ts)
- [test/support/model-overlay-server.ts](test/support/model-overlay-server.ts)

</details>



## Purpose and Scope

This page documents the model management subsystem in QM (`https://github.com/yc-software/qm`). It covers the built-in model catalog (`MODEL_REGISTRY`), runtime model resolution via Pi-models (`src/model/pi-models.ts`), dynamic organization model overlays stored durably (`src/model/model-overlay-store.ts`), custom provider and model gateway integration, and the strict administrative verification pipeline (`src/model/model-verification.ts`).

---

## 1. Model Catalog, Registry & Pi Models

QM relies on `@earendil-works/pi-ai` for foundational model interfaces (`Model<Api>`) and built-in provider bindings. The registry defines standard defaults such as `DEFAULT_AGENT_MODEL_ID` (`claude-opus-5`) and `DEFAULT_CODEX_MODEL_ID` (`gpt-5.6-sol`) [src/model/pi-models.ts:9-10]().

The core static registry is structured as an array of `ModelEntry` items specifying metadata, pricing clones, context limits, and flags (`webui`, `fastMode`, `base`, `auxiliary`) [src/model/pi-models.ts:50-181]().

```mermaid
graph TD
  A["ModelLookupInput"] --> B["lookupRegistryModel"]
  B -->| "Check Overlay Store" | C["ModelOverlayStore"]
  B -->| "Fallback Lookup" | D["lookupModel"]
  D --> E["MODEL_REGISTRY"]
  D --> F["getBuiltinModels"]
  
  classDef default stroke:#333,fill:#fff;
```
*Figure 1: Model lookup path bridging incoming API requests to static registries and dynamic overlays (`src/api/routes/admin/model-registry.ts`).*

Sources: `src/model/pi-models.ts:1-181`, `src/api/routes/admin/model-registry.ts:73-118`

---

## 2. Model Overlays & Durable Store

Organizations can register future or custom models dynamically without editing core code. These are represented as `ModelOverlay` definitions persisted via `DurableMap<StoredModelOverlay>` [src/model/model-overlay-store.ts:7-13]().

### Implementation of `createModelOverlayStore`

The `createModelOverlayStore` function provides statuses, asynchronous refreshes, upserts, and soft deletes [src/model/model-overlay-store.ts:15-146](). 

```mermaid
graph TD
  subgraph "Model Overlay Store"
    A["upsert"] --> B["validateModelOverlay"]
    B --> C["ModelVerifier.probe"]
    C -->| "Success" | D["GenerateFingerprint"]
    D --> E["DurableMap.put"]
    E --> F["refresh"]
  end

  classDef default stroke:#333,fill:#fff;
```
*Figure 2: Durable model overlay write and verification workflow (`src/model/model-overlay-store.ts`).*

- **Upserts**: Every upsert requires explicit administrative consent (`verify: true`) and passes through a live verification check before saving [src/api/routes/admin/model-registry.ts:37-44]().
- **Soft Deletes**: Deleting a model marks it as `disabled: true` in the underlying `DurableMap` rather than erasing audit history [src/model/model-overlay-store.ts:136-144]().

Sources: `src/model/model-overlay-store.ts:1-146`, `src/api/routes/admin/model-registry.ts:9-71`

---

## 3. Custom Providers & Model Gateway

Models can be served via custom protocol endpoints or organizational model gateways. 

- **Custom Providers**: Mapped through `isCustomModelId` and resolved via `resolveCustomModel` [src/model/pi-models.ts:5]() using endpoint definitions in `src/model/provider-endpoints.ts`.
- **Model Gateway**: The `ModelGatewayTransportConfig` routes requests through designated reverse proxies, injecting tenant headers and overriding base URLs [src/model/model-verification.ts:61]() while validating bearer scopes.

Sources: `src/model/pi-models.ts:1-6`, `src/model/model-verification.ts:58-123`

---

## 4. Admin Model Verification Subsystem

To prevent broken or unauthenticated model IDs from being saved to the organization catalog, `createModelVerifier` builds a verification context combining the model spec, endpoint, and credential state [src/model/model-verification.ts:58-123]().

### Verification Security & Fingerprinting
Verification computes a cryptographic fingerprint using `scrypt` key derivation and `createHmac` over the serving credential, endpoint, and model specification [src/model/model-verification.ts:64-113](). 

- **Probing**: The verifier calls `probeModel` to send synthetic text prompts (and fast-mode checks if applicable) [src/model/model-verification.ts:116-120]().
- **Error Mapping**: `verificationFailure` classifies provider errors into structured error codes (`access_denied`, `quota_or_rate_limit`, `model_unavailable`, `unsupported_configuration`, `timeout`, `provider_failure`) while masking raw provider error text [src/model/model-verification.ts:22-56]().

Sources: `src/model/model-verification.ts:1-124`, `docs/admin-model-verification.md:1-28`

---

## 5. API Route Integration

Administrative endpoints for managing models are exposed under `/v1/admin/model-registry` [src/api/routes/admin/model-registry.ts:9-71]().

- `GET /v1/admin/model-registry`: Returns current overlay statuses and available template metadata [src/api/routes/admin/model-registry.ts:15-27]().
- `PUT /v1/admin/model-registry/:model`: Validates `verify: true` consent, executes `ModelVerifier`, and updates the overlay store [src/api/routes/admin/model-registry.ts:28-45]().
- `DELETE /v1/admin/model-registry/:model`: Soft-deletes a model overlay [src/api/routes/admin/model-registry.ts:32-33]().
- `POST /v1/admin/model-registry/lookup`: Queries external provider metadata for a model ID prior to saving [src/api/routes/admin/model-registry.ts:77-118]().

Sources: `src/api/routes/admin/model-registry.ts:1-193`

---

