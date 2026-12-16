<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 6 Model Catalog & Vendor Integration · fetched 2026-11-12 -->

# Model Catalog & Vendor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-18-src-ui-symptom-cluster-review.md
- docs/design/mockups/2026-06-07-apimart-onboarding-card.html
- docs/fixes/2026-09-02-vendor-honest-axes-followup.root-cause.json
- docs/fixes/2026-09-18-vendor-upsert-drops-fields.root-cause.json
- docs/fixes/2026-09-28-channel-model-identity-merge.root-cause.json
- docs/handoff/2026-06-16-seedance-apimart-complete.md
- docs/plan/2026-06-16-kie-seedance-variant-migration.md
- docs/plan/2026-06-16-seedance-apimart-completeness.md
- docs/plan/2026-06-30-agnes-ai-onboarding.md
- docs/plan/2026-09-18-vendor-upsert-completeness.md
- docs/research/2026-09-18-record-rebuild-completeness/prior-art.md
- electron/catalog/apimartImages.ts
- electron/catalog/apimartVideos.ts
- electron/catalog/archetypeIdentifiers.generated.ts
- electron/catalog/archetypeIdentity.test.ts
- electron/catalog/archetypeIdentity.ts
- electron/catalog/archetypeModes.generated.ts
- electron/catalog/archetypeWireDefaults.generated.ts
- electron/catalog/archetypeWireDefaults.image.generated.ts
- electron/catalog/archetypeWireDefaults.video.generated.ts
- electron/catalog/catalogMigrations.ts
- electron/catalog/catalogStore.ts
- electron/catalog/catalogVersion.json
- electron/catalog/credentialBindingWriteDoor.test.ts
- electron/catalog/credentialConfigFields.test.ts
- electron/catalog/credentialConfigFields.ts
- electron/catalog/customConfigSecrets.test.ts
- electron/catalog/customConfigStore.ts
- electron/catalog/kieImages2026.test.ts
- electron/catalog/kieImages2026.ts
- electron/catalog/kieSeedance.test.ts
- electron/catalog/kieSeedance.ts
- electron/catalog/nativeWireProfiles.ts
- electron/catalog/reachGuardConsistency.test.ts
- electron/catalog/reachNoOverNarrow.test.ts
- electron/catalog/referenceReachability.test.ts
- electron/catalog/referenceReachability.ts
- electron/catalog/runwayOfficial.ts
- electron/catalog/runwayRatio.ts
- electron/catalog/seedBuiltins.test.ts
- electron/catalog/seedBuiltins.ts
- electron/catalog/seedModelIdentity.ts
- electron/catalog/seededModelIdentity.test.ts
- electron/catalog/upsertDraft.ts
- electron/catalog/vendorDocAuditWire.test.ts
- electron/catalog/vendorFieldLossRepair.test.ts
- electron/catalog/vendorFieldLossRepair.ts
- electron/catalog/vendorUpsertFieldPreservation.test.ts
- electron/shared/modelArchetypes/nanoBanana.ts
- electron/shared/modelArchetypes/runwayNativeImage.ts
- electron/shared/vendorFieldLossNotice.ts
- electron/shared/videoCapabilities/registry.ts
- scripts/check-platform-archetypes.mjs
- scripts/platform-archetypes-baseline.json
- src/api/desktopClient.ts
- src/assets/vendor-logos/doubao.png
- src/assets/vendor-logos/modelscope.png
- src/assets/vendor-logos/volcengine.png
- src/config/knownVendors.test.ts
- src/config/knownVendors.ts
- src/config/modelIdentity.channelMerge.test.ts
- src/design/decisionBar.tsx
- src/i18n/locales/modelDisplayText.ts
- src/i18n/modelDisplayTextExpansion.test.ts
- src/ui/onboarding/CustomVendorCard.tsx
- src/ui/onboarding/CustomVendorManage.tsx
- src/ui/onboarding/FoldableModelCard.tsx
- src/ui/onboarding/VendorBaseUrlField.tsx
- src/ui/onboarding/VendorFieldLossNotice.tsx
- src/ui/onboarding/VendorOnboardCard.tsx
- src/ui/onboarding/catalogReadFailureIsVisible.test.ts
- src/ui/onboarding/useOnboardingDrawerCatalog.ts
- src/ui/onboarding/vendorDeleteAction.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.test.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts
- src/workbench/generationCanvas/nodes/controls/channelModeReach.test.ts
- src/workbench/generationCanvas/nodes/controls/channelModeReach.ts
- src/workbench/generationCanvas/nodes/controls/useChannelCreateBody.test.ts
- src/workbench/generationCanvas/nodes/controls/useChannelCreateBody.ts
- tests/ux/volcengine-speech-credential.walk.mjs

</details>



The **Model Catalog** is Nomi's centralized system that defines and manages AI model capabilities, vendor integrations, and how user-facing abstractions connect to concrete API requests. It effectively bridges the high-level **natural language space** (what users see and configure) with the low-level **code entity space** (vendor-specific HTTP operations), enabling consistent workflows across multiple vendors.

This page provides a high-level overview of the model catalog system, covering archetypes, vendors, mappings, and the seeding/reconciliation pipeline. Detailed technical information is available in the child pages linked below.

---

## System Architecture Overview

The catalog system can be conceptually divided into three layers:

| Natural Language Concept | Code Entity / Symbol | Description |
|-------------------------|---------------------|-------------|
| **Model Archetype**     | `ModelArchetype` ([electron/shared/modelArchetypes/types.ts:17-67]()) | Defines model capabilities, modes, slots, and parameter controls independent of any vendor. |
| **Vendor**              | `Vendor` ([electron/catalog/types.ts:122-142]()) | Specifies vendor credentials, base URL, authentication method, and other transport details. |
| **Mapping**             | `Mapping` ([electron/catalog/types.ts:205-223]()) | Connects a `taskKind` (capability) to one or more HTTP operation templates for specific vendors. |
| **Variant**             | `ModelArchetypeVariant` ([electron/shared/modelArchetypes/types.ts:117-134]()) | Represents specialized subtypes of archetypes (e.g. "Standard" vs. "Fast") with parameter overrides. |

The system maintains a **catalog store** with all known vendors, models, and mappings, continually synchronized against builtin curated seeds and user onboarding actions.

### Architecture Diagram: Bridging Natural Language Space to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space (UI/Logic)"
        UserSelect["User selects model & mode"] --> Archetype["ModelArchetype (e.g., seedance-2)"]
        Archetype --> Mode["Archetype Mode (e.g., first-frame)"]
        Archetype --> Variant["Variant (e.g., fast)"]
    end

    subgraph "Archetype Resolution"
        ResolveArchetype["resolveArchetypeForModel()"] -- Matches modelKey patterns --> Archetype
        VariantSpec["specializeArchetypeForVariant()"] -- Applies paramOverrides --> SpecializedArchetype["Specialized Archetype"]
    end

    subgraph "Catalog Store & Mappings"
        CatalogStore["catalogStore: CatalogState"] --- VendorList["Vendors list"]
        CatalogStore --- ModelsList["Models list"]
        CatalogStore --- MappingsList["Mappings list"]

        VendorSelect["Select vendor for model"] --- MappingsList
        MappingsList -- Provides HttpOperation templates --> HttpRequest["HttpOperation template (e.g. POST /api/v1/jobs/createTask)"]
    end

    subgraph "Transmission to Vendor API"
        HttpRequest --> VendorApi["Vendor API (e.g., Kie.ai)"]
    end

    UserSelect -.-> ResolveArchetype
    SpecializedArchetype -.-> HttpRequest
    VendorList -.-> VendorSelect
```

**Sources:**  
- Archetypes: [electron/shared/modelArchetypes/types.ts:17-67](), [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:1-162]()  
- Vendors & Mappings: [electron/catalog/types.ts:122-142](), [electron/catalog/types.ts:205-223]()  
- Builtin seeding & reconciliation: [electron/catalog/seedBuiltins.ts:1-130](), [electron/catalog/catalogStore.ts:1-145]()

---

## 6.1 Model Archetypes

Model Archetypes define the core capabilities and parameterization of AI models independent of vendors. Each archetype includes:

- **Modes**: Different generation or input modes for a model (e.g., Text-to-Video, First Frame, or Full Reference in Seedance) that influence UI controls and API payload structure.
- **Slots**: Named input references such as frames or reference images/videos.
- **Variant Axis**: Defines model variants (e.g. Standard, Fast) with parameter or identifier overrides, allowing multiple variants of an archetype to coexist and be selected dynamically.
- **Parameter Controls**: UI controls for parameters like resolution, seed, CFG strength, mapped from archetype specs.

Archetypes serve as the stable "binding contracts" that guarantee consistent UI and internal behavior even as vendors and specific API implementations evolve.

For detailed registry, slot types, and specialization logic, see [Model Archetypes](#6.1).

**Sources:**  
- Archetypes types and logic: [electron/shared/modelArchetypes/types.ts:17-67](), [src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts:1-162](), [electron/shared/modelArchetypes/index.ts:80-100]()

---

## 6.2 Catalog Store & Builtin Seeding

The `catalogStore` is the local persistence and reconciliation engine that holds:

- Vendors list (with credentials, enabled flags, base URLs)
- Models list (linked to vendors, with archetypes and labels)
- Mappings list (HTTP operation templates mapping task kinds to vendor APIs)

It supports migrations, versioning, and syncing with builtin curated seeds such as Seedance, MiniMax, Apimart, and others.

Key features:

- **Idempotent Seeding**: `applyBuiltinSeeds` is a pure function injecting curated models, mappings, and vendors whenever the app starts, skipping user-modified entries and recovering from drift automatically.
- **Reconciliation**: Functions like `reconcileModels` and `reconcileMappings` detect upstream code changes and patch the user's catalog safely.
- **Read Caching & Migration**: Smart caching and migration logic avoids unnecessary reads/writes and maintains backward compatibility.
- **Field Preservation**: Vendor data updates preserve user edits to fields like `baseUrlHint` or `enabled` flags.

The store provides lookup APIs and manages state for all dependent systems.

For full implementation and migration details, see [Catalog Store & Builtin Seeding](#6.2).

**Sources:**  
- Store and seeding: [electron/catalog/catalogStore.ts:1-145](), [electron/catalog/seedBuiltins.ts:1-130](), [electron/catalog/seedBuiltins.test.ts:1-119]()

---

## 6.3 Vendor Implementations & Request Pipeline

Each integrated vendor defines concrete request mappings and transport logic, translating Nomi's abstract `taskKind` and parameters into HTTP requests.

Highlights of vendor integrations include:

- **Kie**: Supports multiple video and image models (Seedance, HappyHorse, Kling) using nested JSON bodies and multi-step task lifecycle [electron/catalog/kieSeedance.ts:40-69]().

- **Apimart**: Aggregator platform providing flat JSON request bodies for images, videos, and audio tasks. Multiple mappings cover standard video generation and variant merges [electron/catalog/apimartVideos.ts:1-135]().

- **Volcengine**: ByteDance-backed service supporting Seedream and Seedance with multi-part credential handling (including separate Speech product credentials), specialized API endpoint templates, and vendor-specific quirks [src/config/knownVendors.ts:94-126]().

- **ComfyUI, ModelScope, Dreamina, RunningHub**: Other supported vendors each with per-vendor catalog files defining mappings, operations, and authentication.

The vendor layer includes components like:

- `HttpOperation` templates specifying method, path, headers, and body
- `buildHttpRequest` functions rendering requests at runtime with slot and parameter substitution
- Single-exit paid request handling (`requestVendor`)
- Hardened fetch policies enforcing outbound restrictions

For full details and per-vendor specifics, see the dedicated [Vendor Implementations & Request Pipeline](#6.3).

**Sources:**  
- Kie & apimart mappings: [electron/catalog/kieSeedance.ts:40-69](), [electron/catalog/apimartVideos.ts:1-135]()  
- Vendor credentials & config: [src/config/knownVendors.ts:50-126]()  
- Seed builtins vendor seeds: [electron/catalog/seedBuiltins.ts:16-74]()

---

## 6.4 Model Onboarding & Certification

The onboarding system enables users to add new vendors and manage API keys with a unified, vendor-agnostic UI. It derives UI components dynamically from:

- The `KNOWN_VENDORS` registry holding presentation metadata like logos and promo URLs
- The `catalogStore` reflecting current vendor state, API key status, and available models
- Credential field schemes supporting single or multi-field inputs with customizable join logic (e.g., Volcengine speech needing App ID + Access Token fields joined by colon)
- Connection state detection and live validation probes

### Onboarding UI Structure

```mermaid
graph TD
    subgraph OnboardingUI
        O["OnboardingDrawer"]
        AV["Available Vendors Group"]
        CV["Connected Vendors Section"]
        VOC["VendorOnboardCard"]
        FMC["FoldableModelCard"]
        MCG["ModelChipGroups"]

        O --> AV
        O --> CV
        AV --> VOC
        CV --> VOC
        VOC --> FMC
        VOC --> MCG
    end

    subgraph DataSources
        KV["KNOWN_VENDORS registry"]
        CS["catalogStore"]
        DB["DesktopBridge IPC"]

        KV -- Provides logos, labels --> VOC
        CS -- Provides models, API keys --> O
        DB -- IPC calls for upsert, health checks --> VOC
    end
```

The UI cleanly separates connected vendors (with API keys) from available ones, allows in-place key entry and edits, and displays capability badges per vendor. Connections trigger background credential verification, and onboarding cards prompt for missing or incomplete credentials.

For in-depth onboarding flows, credential validation, and AI-assisted integration dispatch, see [Model Onboarding & Certification](#6.4).

**Sources:**  
- Onboarding components: [src/ui/onboarding/VendorOnboardCard.tsx:1-182](), [src/ui/onboarding/OnboardingDrawer.tsx:40-160]()  
- Known vendor metadata: [src/config/knownVendors.ts:1-154]()

---

# Summary

This model catalog subsystem enables Nomi to:

- Represent model capabilities abstractly with archetypes, variants, and parameter controls
- Manage a persistent, reconciled store of models, vendors, and mappings with builtin curated seeds
- Translate user-facing tasks into precise HTTP operations per vendor integration
- Provide a dynamic, vendor-agnostic onboarding UI with multi-part credential support

For detailed technical specifics, please visit the child pages:

- [Model Archetypes](#6.1)  
- [Catalog Store & Builtin Seeding](#6.2)  
- [Vendor Implementations & Request Pipeline](#6.3)  
- [Model Onboarding & Certification](#6.4)  

---

*Page 6 of the Nomi Documentation Wiki*

# END

---

