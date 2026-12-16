<!-- source: DeepWiki mcp.deepwiki.com · repo wealthfolio/wealthfolio · page 6 Activity Import & CSV Pipeline · fetched 2026-11-12 -->

# Activity Import & CSV Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/src/lib/schemas.ts](apps/frontend/src/lib/schemas.ts)
- [apps/frontend/src/pages/activity/import/activity-import-page.tsx](apps/frontend/src/pages/activity/import/activity-import-page.tsx)
- [apps/frontend/src/pages/activity/import/components/import-columns.tsx](apps/frontend/src/pages/activity/import/components/import-columns.tsx)
- [apps/frontend/src/pages/activity/import/components/import-review-grid.tsx](apps/frontend/src/pages/activity/import/components/import-review-grid.tsx)
- [apps/frontend/src/pages/activity/import/components/mapping-table-cells.tsx](apps/frontend/src/pages/activity/import/components/mapping-table-cells.tsx)
- [apps/frontend/src/pages/activity/import/components/mapping-table.tsx](apps/frontend/src/pages/activity/import/components/mapping-table.tsx)
- [apps/frontend/src/pages/activity/import/context/import-actions.ts](apps/frontend/src/pages/activity/import/context/import-actions.ts)
- [apps/frontend/src/pages/activity/import/context/import-context.tsx](apps/frontend/src/pages/activity/import/context/import-context.tsx)
- [apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts](apps/frontend/src/pages/activity/import/hooks/use-import-mapping.ts)
- [apps/frontend/src/pages/activity/import/steps/confirm-step.tsx](apps/frontend/src/pages/activity/import/steps/confirm-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/mapping-step-unified.tsx](apps/frontend/src/pages/activity/import/steps/mapping-step-unified.tsx)
- [apps/frontend/src/pages/activity/import/steps/review-step.tsx](apps/frontend/src/pages/activity/import/steps/review-step.tsx)
- [apps/frontend/src/pages/activity/import/steps/upload-step.tsx](apps/frontend/src/pages/activity/import/steps/upload-step.tsx)
- [apps/frontend/src/pages/activity/import/utils/default-activity-template.ts](apps/frontend/src/pages/activity/import/utils/default-activity-template.ts)
- [apps/frontend/src/pages/activity/import/utils/draft-utils.test.ts](apps/frontend/src/pages/activity/import/utils/draft-utils.test.ts)
- [apps/frontend/src/pages/activity/import/utils/draft-utils.ts](apps/frontend/src/pages/activity/import/utils/draft-utils.ts)
- [apps/frontend/src/pages/activity/import/utils/validation-utils.ts](apps/frontend/src/pages/activity/import/utils/validation-utils.ts)

</details>



The Activity Import and CSV Pipeline is a multi-stage system designed to ingest financial data from external sources—primarily CSV files and cloud broker connections—into the Wealthfolio portfolio engine. It focuses on normalization, asset resolution, and deduplication to ensure data integrity before persistence.

## System Overview

The pipeline supports two primary ingestion paths:
1.  **CSV Import Wizard**: A reactive, step-based UI for manual file uploads, column mapping, and data review.
2.  **Wealthfolio Connect (Broker Sync)**: An automated path for syncing activities and holdings directly from financial institutions via a cloud API.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Ingestion Sources"
        CSV["CSV File"]
        Connect["Wealthfolio Connect (Broker API)"]
    end

    subgraph "Frontend Pipeline (ImportContext)"
        Parser["CSV Parser (PapaParse)"]
        Mapper["Field/Activity Mapping"]
        AssetRes["Asset Identity Resolution"]
        Validator["Draft Validator"]
    end

    subgraph "Backend Processing"
        API["ActivityService / BrokerSyncService"]
        Idem["Idempotency / Duplicate Check"]
        Engine["Portfolio Engine (Snapshots)"]
    end

    CSV --> Parser
    Parser --> Mapper
    Mapper --> AssetRes
    AssetRes --> Validator
    Connect --> API
    Validator -- "bulkCreateActivities" --> API
    API --> Idem
    Idem --> Engine
```

**Sources:** [apps/frontend/src/pages/activity/import/activity-import-page.tsx:71-111](), [apps/frontend/src/pages/activity/import/context/import-context.tsx:27-40]()

---

## CSV Import Wizard

The CSV Import Wizard is a stateful multi-step flow managed by the `ImportContext`. It allows users to transform arbitrary CSV structures into valid Wealthfolio `Activity` entities.

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ImportProvider` | Manages the `ImportState` machine and transitions. | [import-context.tsx:229-250]() |
| `UploadStep` | Handles file selection, encoding, and initial parsing. | [upload-step.tsx:68-137]() |
| `MappingStepUnified` | Associates CSV headers with domain fields (Date, Amount, etc.). | [mapping-step-unified.tsx:53-140]() |
| `AssetReviewStep` | Resolves tickers/ISINs to canonical `Asset` identities. | [asset-review-step.tsx:1-50]() |
| `ReviewStep` | Final data grid for editing and resolving validation errors. | [review-step.tsx:91-163]() |

### Import State Machine
The wizard follows a strict sequence of steps, transitioning through different views while maintaining a list of `DraftActivity` objects.

```mermaid
stateDiagram-v2
    [*] --> upload: File Selected
    upload --> mapping: Parse Config Set
    mapping --> assets: Headers Mapped
    assets --> review: Assets Resolved
    review --> confirm: Validation Passed
    confirm --> result: API Response
    result --> [*]
```

For detailed technical implementation of the wizard, including `draft-utils` and the `ImportReviewGrid`, see **[CSV Import Wizard](#6.1)**.

**Sources:** [apps/frontend/src/pages/activity/import/context/import-context.tsx:113-137](), [apps/frontend/src/pages/activity/import/activity-import-page.tsx:86-111]()

---

## Wealthfolio Connect & Broker Sync

Wealthfolio Connect provides an automated alternative to CSV imports by fetching data directly from financial institutions. This path uses a specialized pipeline that handles incremental updates and account linking.

### Pipeline Features
*   **SyncOrchestrator**: Manages the lifecycle of a connection sync, from authentication to data ingestion.
*   **Tracking Modes**: Supports both `TRANSACTIONS` (activity-based) and `HOLDINGS` (snapshot-based) tracking.
*   **Waterline Strategy**: Uses cursors/dates to perform incremental fetches, avoiding duplicate processing of old data.
*   **Confidence Scoring**: Assigns scores to asset resolutions to determine if manual user intervention is required.

For details on the cloud API client and the `SyncOrchestrator` pipeline, see **[Wealthfolio Connect & Broker Sync](#6.2)**.

**Sources:** [apps/frontend/src/lib/schemas.ts:84-112](), [apps/frontend/src/pages/activity/import/utils/activity-import-profile.ts:16-33]()

---

## Data Normalization & Validation

Before activities are committed to the database, they undergo rigorous normalization. This ensures that variations in CSV formatting (e.g., date formats, currency symbols, or negative numbers for withdrawals) are unified.

### Code Entity Association

```mermaid
classDiagram
    class DraftActivity {
        +rowIndex: number
        +status: DraftActivityStatus
        +errors: Record
        +isEdited: boolean
    }
    class DraftUtils {
        +validateDraft(draft)
        +parseDateValue(value, format)
        +mapActivityType(csvValue, mappings)
    }
    class ValidationUtils {
        +validateTickerSymbol(symbol)
        +normalizeNumericValue(value)
        +calculateCashActivityAmount(qty, price)
    }
    class ImportMappingData {
        +fieldMappings: Record
        +activityMappings: Record
        +symbolMappings: Record
    }

    DraftActivity ..> DraftUtils : validated by
    DraftUtils ..> ValidationUtils : uses for parsing
    DraftUtils ..> ImportMappingData : applies
```

### Core Utilities
*   **`validateDraft`**: Checks for required fields, valid dates, and account compatibility. [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:172-210]()
*   **`normalizeNumericValue`**: Strips currency symbols, commas, and handles parentheses for negative values. [apps/frontend/src/pages/activity/import/utils/validation-utils.ts:108-138]()
*   **`mapActivityType`**: Uses `activityMappings` to translate broker-specific strings (e.g., "Buy Order") to internal `ActivityType.BUY`. [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:116-122]()

**Sources:** [apps/frontend/src/pages/activity/import/utils/draft-utils.ts:15-90](), [apps/frontend/src/pages/activity/import/utils/validation-utils.ts:1-37]()

---

## Sub-Pages
*   **[CSV Import Wizard](#6.1)**: Deep dive into the state machine, mapping logic, and the `ImportReviewGrid`.
*   **[Wealthfolio Connect & Broker Sync](#6.2)**: Technical details of the cloud sync orchestrator and automated ingestion.

---

