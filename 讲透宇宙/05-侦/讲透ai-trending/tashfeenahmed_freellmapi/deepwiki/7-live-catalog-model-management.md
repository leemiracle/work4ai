<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 7 Live Catalog & Model Management · fetched 2026-11-19 -->

# Live Catalog & Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docs/en/install/01-install.md](docs/en/install/01-install.md)
- [server/src/__tests__/services/catalog-sync.test.ts](server/src/__tests__/services/catalog-sync.test.ts)
- [server/src/__tests__/services/declarative-config.test.ts](server/src/__tests__/services/declarative-config.test.ts)
- [server/src/routes/premium.ts](server/src/routes/premium.ts)
- [server/src/services/catalog-sync.ts](server/src/services/catalog-sync.ts)
- [server/src/services/declarative-config.ts](server/src/services/declarative-config.ts)

</details>



The Model Catalog is the backbone of FreeLLMAPI, providing the metadata (ranks, limits, capabilities) required for the routing engine to function. While initial models are seeded via migrations `[server/src/db/migrations/20260101_000000_legacy_baseline.ts:10-35]()`, the system maintains a live state by synchronizing with a remote, signed catalog service. This ensures that model metadata remains accurate as providers update their offerings without requiring a full application binary update.

For deep technical details, see the child pages:
- [Catalog Sync & Signature Verification](#7.1)
- [Model Discovery, State & Tombstones](#7.2)

---

## Catalog Sync & Tiers

The `catalog-sync` service running in `[server/src/services/catalog-sync.ts:23-25]()` keeps the local SQLite database in sync with the published catalog feed. The system operates on a two-tier cadence:
*   **Live Tier:** Refreshed every 2-3 days. Requires a valid Premium license key stored under `premium_license_key` `[server/src/services/catalog-sync.ts:58-61]()`, `[server/src/services/catalog-sync.ts:26-28]()`.
*   **Monthly Tier:** A slower snapshot refreshed once a month, serving as a self-healing mechanism for free installations `[server/src/services/catalog-sync.ts:26-28]()`.

To prevent Man-in-the-Middle (MITM) attacks or compromised CDNs, payloads are verified using Ed25519 signature checks against a pinned public key `[server/src/services/catalog-sync.ts:44-47]()`, `[server/src/services/catalog-sync.ts:28-31]()`.

For full details on fetching logic, signature verification, and license validation, see [Catalog Sync & Signature Verification](#7.1).

Sources: `[server/src/services/catalog-sync.ts:23-73]()`, `[server/src/db/migrations/20260101_000000_legacy_baseline.ts:36-43]()`

---

## Catalog Application & Conflict Resolution

The function `applyCatalog()` in `[server/src/services/catalog-sync.ts:241]()` merges remote data into the local `models` table within an atomic transaction. It balances upstream updates with user customizations, manual disables, and tombstones.

### Rules of Engagement
| Scenario | Resolution Logic | Code Reference |
| :--- | :--- | :--- |
| **Metadata Update** | `display_name`, `intelligence_rank`, `limits`, and `context_window` track the catalog feed. | `[server/src/services/catalog-sync.ts:243-255]()` |
| **Local Overrides** | User-configured overrides in `model_overrides` are reapplied via `applyAllModelOverrides()`. | `[server/src/services/catalog-sync.ts:9-11]`, `[server/src/services/model-state.ts:64-73]()` |
| **Manual Disables** | User manual disables (`enabled=0`) survive catalog updates, but dead upstream models are forced off. | `[server/src/services/catalog-sync.ts:246-248]()` |
| **Custom Models** | Custom endpoints and platform `custom` models are untouched by synchronization. | `[server/src/services/catalog-sync.ts:249-250]`, `[server/src/__tests__/services/catalog-sync.test.ts:175-188]()` |
| **Vanished Models** | Models removed from the catalog feed are purged along with their `fallback_config` entries. | `[server/src/services/catalog-sync.ts:252-254]()` |

### Data Flow: Catalog to Database
This diagram bridges Natural Language concepts to code entities inside `[server/src/services/catalog-sync.ts]()` and SQLite.

```mermaid
graph TD
    subgraph "Remote Catalog Space"
        C["Catalog Object"]
        CM["CatalogModel"]
        CE["CatalogEmbedding"]
        CT["CatalogTranscriptionModel"]
        CV["CatalogVideoModel"]
    end

    subgraph "Code Entity Space (catalog-sync.ts)"
        FN_AC["applyCatalog()"]
        FN_V["isCatalog() validation"]
        FN_AOM["applyAllModelOverrides()"]
        FN_EAMIP["ensureAllModelsInProfiles()"]
    end

    subgraph "SQLite Database Space"
        DB_M[("models table")]
        DB_F[("fallback_config table")]
        DB_PM[("profile_models table")]
        DB_EM[("embedding_models table")]
        DB_MM[("media_models table")]
    end

    C --> FN_V
    FN_V --> FN_AC
    CM -- "upsert chat models" --> DB_M
    CM -- "ensure fallback config" --> DB_F
    CE -- "upsert embedding models" --> DB_EM
    CT -- "upsert transcription models" --> DB_MM
    CV -- "upsert video models" --> DB_MM
    FN_AC -- "calls applyAllModelOverrides()" --> DB_M
    FN_AC -- "calls ensureAllModelsInProfiles()" --> DB_PM
```
Sources: `[server/src/services/catalog-sync.ts:162-180]`, `[server/src/services/catalog-sync.ts:241-280]`, `[server/src/services/model-state.ts:122-129]`, `[server/src/services/catalog-sync.ts:9-11]()`

For full conflict resolution logic, see [Catalog Sync & Signature Verification](#7.1).

---

## Model Lifecycle, State & Tombstones

The system tracks model lifecycle states to ensure user intent and upstream availability are respected:
1.  **User Deletions:** When a model is deleted via `DELETE /api/models/:id`, a user tombstone is recorded via `[server/src/routes/models.ts:186-192]()` and `[server/src/services/model-state.ts:131-151]()`.
2.  **Upstream Retirement:** Permanently retired models trigger `retireCatalogModelUpstream()`, marking them as disabled while preserving rows for potential reinstatement `[server/src/services/model-state.ts:164-177]()`.
3.  **Local Overrides:** User modifications are persisted via `upsertModelOverrides()` and merged during sync `[server/src/services/model-state.ts:64-73]()`.

For details on runtime discovery, custom endpoints, and tombstone management, see [Model Discovery, State & Tombstones](#7.2).

Sources: `[server/src/services/model-state.ts:75-200]`, `[server/src/routes/models.ts:130-177]()`

---

## Quirk Management & Overrides

Quirks supply metadata flags to warn users or modify provider behavior (e.g., rate-limit constraints or single-tool-call enforcement) `[server/src/services/catalog-sync.ts:85-91]()`. They target specific platforms or model globs with severity levels like `blocker`, `warning`, or `info` `[server/src/services/catalog-sync.ts:89-92]()`.

For details on quirk targets and application, see [Catalog Sync & Signature Verification](#7.1).

Sources: `[server/src/services/catalog-sync.ts:85-92]()`, `[server/src/services/catalog-sync.ts:179]()`

---

## Embeddings & Media Catalog

Catalog synchronization extends beyond chat models to manage specialized modalities through dedicated registries:
1.  **Embeddings:** The `embeddings` registry updates `embedding_models`, scoped by family to protect vector spaces `[server/src/services/catalog-sync.ts:169]`, `[server/src/services/embeddings.ts:1-5]()`.
2.  **Media & Transcription:** Image, audio, video, and transcription models populate the `media_models` table with distinct modalities `[server/src/services/catalog-sync.ts:20-21]`, `[server/src/services/media.ts:3-39]()`.

### Modality Entity Mapping
```mermaid
graph LR
    subgraph "Catalog JSON Space"
        CM["models[] (text)"]
        CE["embeddings[]"]
        CT["transcriptionModels[]"]
        CV["videoModels[]"]
    end

    subgraph "Code Entity & DB Space (media.ts / embeddings.ts)"
        DB_M[("models table")]
        DB_EM[("embedding_models table")]
        DB_MM[("media_models table")]
    end

    CM --> DB_M
    CE --> DB_EM
    CT --> DB_MM
    CV --> DB_MM
```
Sources: `[server/src/services/catalog-sync.ts:118-179]`, `[server/src/services/embeddings.ts:48-52]`, `[server/src/services/media.ts:34-52]()`

For comprehensive coverage of custom endpoints and discovery, see [Model Discovery, State & Tombstones](#7.2).

---

