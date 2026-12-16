<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · extra page Migration UI and API Hooks · fetched 2026-11-13 -->

# Migration UI and API Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.secrets.baseline](.secrets.baseline)
- [src/frontend/src/locales/de.json](src/frontend/src/locales/de.json)
- [src/frontend/src/locales/en.json](src/frontend/src/locales/en.json)
- [src/frontend/src/locales/es.json](src/frontend/src/locales/es.json)
- [src/frontend/src/locales/fr.json](src/frontend/src/locales/fr.json)
- [src/frontend/src/locales/ja.json](src/frontend/src/locales/ja.json)
- [src/frontend/src/locales/ko.json](src/frontend/src/locales/ko.json)
- [src/frontend/src/locales/pt.json](src/frontend/src/locales/pt.json)
- [src/frontend/src/locales/zh-Hans.json](src/frontend/src/locales/zh-Hans.json)
- [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/catalog.test.ts](src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/catalog.test.ts)
- [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx](src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx)
- [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx](src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx)
- [src/frontend/src/pages/SettingsPage/pages/MigrationPage/catalog.ts](src/frontend/src/pages/SettingsPage/pages/MigrationPage/catalog.ts)

</details>



This page describes the **Migration UI and API Hooks** subsystem of Langflow, specifically focusing on frontend implementation of the `MigrationPage`, React Query hooks for migration API interaction, streaming the migration copy progress, and the usage of localized strings for UI text. It serves as a leaf-level technical detail page under the broader migration topic (section 4.19).

---

## Purpose and Scope

Langflow supports instance migration and data storage upgrades. Migration involves multi-step processes including source checks, destination configuration, secret key verification, pausing ongoing changes, backing up, copying data (database, knowledge bases, files), target verification, and starting the new instance on migrated data. The frontend provides an interactive multi-step migration UI (`MigrationPage`) that manages this flow.

This page documents:

- The **MigrationPage** and its step components UI flow with detail about each step's role.
- React Query **hooks** (`useMigrationQuery`, mutations) that interact with migration REST endpoints supporting queries and mutations.
- The **streaming mechanism** that keeps the frontend updated on copy progress with events parsed incrementally.
- Use of **i18n localized strings** to show appropriate migration status messages and instructions.

This enables developers to understand the data flow between UI and backend migration API, how UI reflects and controls migration state, and how localization enhances user experience.

---

## 1. MigrationPage UI Steps

The frontend's migration user interface is comprised of a sequence of React components representing the ordered steps of migration. Each step corresponds to a distinct phase of the overall migration process, rendering forms, status indicators, confirmations, or error states.

### Key Step Components

- **StartStep** / **MoveComplete**: Initial and final states of migration, giving user control to begin or concluding confirm [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:18]().
- **DestinationsStep**: Collects destination configuration for database, knowledge bases, and file storage. The form validates and saves destinations [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:13]().
- **CheckTargetStep**: Verifies the target instance's readiness [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:13]().
- **BackupStep**: Controls backing up local data before migration copy [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:12]().
- **CopyStep**: Displays real-time copying progress and handles copy decisions/interactions [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:14]().
- **SecretKeyStep**: Verifies the secret key fingerprint for new instance [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:17]().
- **PauseStep** (and `PausedBanner`, `Recovery`, `Waiting`): Manages pausing state of the instance changes during migration with UI feedback [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:16]().

The steps' states are driven by the migration **state** object fetched from the backend. Each step reacts to the state of the current migration record and allows advancing or retrying the migration based on backend responses.

### UI Behavior Notes

- Steps lock out or enable controls based on migration progress and backend signals.
- Password fields or sensitive inputs are marked accordingly [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:73-75]().
- Buttons and user actions trigger API mutations to proceed through migration phases [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx:210-212]().
- Copy steps display streaming progress.
- Pause step shows banners or recovery options conditional on migration pause state.

The comprehensive test suite for step behaviors ensures UI correctness in varying migration states, including network errors and refusals by the backend [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:1-188]().

Sources: [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:1-188](), [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx:1-215]()

---

## 2. React Query Hooks for Migration API

The frontend implements a set of React Query hooks under the migration query module that facilitate querying and mutating migration-related data against backend REST APIs `/api/v1/migration`.

### Main Hooks

- **useMigrationQuery(enabled = true):**
  Fetches the current migration state (`MigrationState`), including the instance info, migration record, step statuses, findings, destinations, secret key verification, pause info, backup state, copy runs, etc. Refetching happens conditionally during running or paused states for near real-time freshness. Supports retries on dropped connections.
  (`useQuery` with key `migrationKeys.all`) [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx:18-19]()

- **useAcceptFindingMutation()** and **useWithdrawFindingMutation():**
  Mutations allowing acceptance or withdrawal of migration preflight findings toggled by the admin to proceed or halt migration on warnings.
  Update the query cache on success.

- **useSaveDestinationsMutation():**
  Mutates destination configuration data submitted by the user, saving connection info for DB, vectors, and files. Passwords/keys remain server-side, not exposed in responses.

- **useVerifySecretKeyMutation():**
  Mutates a request that verifies if the secret key fingerprint of the new instance matches that of the current instance, without sending the actual key.

- **usePauseMutation()** and **useResumeMutation():**
  Mutations to pause or resume changes to the instance during migration. The backend enforces pause during write operations; the admin can unblock when safe.
  The resume mutation supports optionally confirming the rollback information from the admin.

- **useCancelJobMutation():**
  Cancels ongoing migration jobs such as copy or backup operations based on job-specific API routes.

- **useDownloadDatabaseMutation(onSuccess):**
  Handles fetching a consistent SQLite database copy as a downloadable blob stream from the backend after a backup step completes. Important to receive full copy despite page state changes.

### Internal Utilities

- **runSourceChecks()** is a helper that triggers backend source checks via streaming POST request, using an `AbortController` to handle cancellation. It calls an `onEvent` callback as each new check event arrives asynchronously from the server stream, supporting partial UI update and responsiveness.

- **useStepMutation(body => Promise):**
  Generic mutation hook wrapping step mutations that set the cache on success and invalidate on error, handling optimistic UI updates and consistency.
  This is used internally for all step mutations.

Sources: [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:1-188](), [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx:1-215]()

---

## 3. Streaming Copy Progress Handling

The migration copy process (copying database/knowledge bases/files) sends a streaming event feed from the server, enabling the frontend to display detailed progress updates and respond to decisions interactively.

### CopyEvent Structure

Events in the stream have the following shape:

```ts
interface CopyEvent {
  event: "progress" | "item" | "report" | "error" | "decision_needed" | "end";
  seq: number;
  phase?: string;        // progress phase: e.g. checking, preparing_target, copying
  done?: number;         // progress done units
  total?: number | null; // progress total units
  bytes?: number;        // bytes copied for file copy steps
}
```

Frontend uses these incremental events to update:

- Status phase text ("Backing up your data", "Copying your data", etc.) [src/frontend/src/locales/en.json:5-7]()
- Progress bars and counters (items copied, bytes copied)
- Warnings or error messages per item if a copy error occurred
- Required admin decisions to exclude or accept orphan rows or items blocking copy
- Final copy report when a step ends successfully or fails

This streaming approach avoids waiting for whole step completion before UI responds and keeps admins informed with near real-time feedback.

Sources: [src/frontend/src/locales/en.json:1-34](), [src/frontend/src/pages/SettingsPage/pages/MigrationPage/catalog.ts:1-176]()

---

## 4. Localized Migration Copy UI Text

The migration UI leverages i18next-based localization support to show messages in the user's selected language (English, French, Japanese, Spanish, Chinese Simplified, German, Korean, Portuguese, etc.).

### Migration-related localization keys include:

| Key | English Text | Usage |
|---|---|---|
| `storageUpgrade.title` | "Upgrading your data" | Main title of the migration page [src/frontend/src/locales/en.json:3]() |
| `storageUpgrade.queued` | "Waiting to upgrade" | Status when migration is queued [src/frontend/src/locales/en.json:4]() |
| `storageUpgrade.backingUp` | "Backing up your data" | Status during backup step [src/frontend/src/locales/en.json:5]() |
| `storageUpgrade.reading` | "Reading existing vectors" | Status reading vectors (knowledge bases) [src/frontend/src/locales/en.json:6]() |
| `storageUpgrade.copying` | "Copying your data" | Status during copy step [src/frontend/src/locales/en.json:7]() |
| `storageUpgrade.verifying` | "Verifying the upgrade" | Post-copy verification status [src/frontend/src/locales/en.json:8]() |
| `storageUpgrade.complete` | "Upgrade complete" | Migration complete success message [src/frontend/src/locales/en.json:9]() |
| `storageUpgrade.needsAttention` | "Storage upgrade needs attention" | Alert that manual intervention needed [src/frontend/src/locales/en.json:10]() |
| `storageUpgrade.automatic` | "Langflow is upgrading this base automatically..." | Explanation shown when auto migration enabled [src/frontend/src/locales/en.json:11]() |
| `storageUpgrade.contactAdmin` | "This base needs a storage upgrade..." | Instruction to contact admin if auto migration disabled [src/frontend/src/locales/en.json:12]() |
| `storageUpgrade.disabled` | "Enable LANGFLOW_KNOWLEDGE_BASE_AUTO_MIGRATE..." | Guidance on enabling auto migration [src/frontend/src/locales/en.json:13]() |
| `storageUpgrade.stopOtherInstances` | "Stop all other Langflow processes..." | Instructions during pause or conflict [src/frontend/src/locales/en.json:15]() |
| `storageUpgrade.validationFailed` | "The copy failed validation..." | Error message when copy fails validation [src/frontend/src/locales/en.json:18]() |

These localized strings are imported and used in the UI components to present consistent and translated user explanations, prompts, and feedback messages during migration.

Sources: [src/frontend/src/locales/en.json:1-34](), [src/frontend/src/locales/zh-Hans.json:1-34](), [src/frontend/src/locales/fr.json:1-34](), [src/frontend/src/locales/de.json:1-34](), [src/frontend/src/locales/es.json:1-34](), [src/frontend/src/locales/pt.json:1-34](), [src/frontend/src/locales/ja.json:1-34](), [src/frontend/src/locales/ko.json:1-34]()

---

## 5. Data and Control Flow Diagram

Title: "Migration UI and API Execution Architecture"

```mermaid
flowchart TD
  subgraph FE["Frontend Code Entity Space"]
  MP["MigrationPage"]
  StepCmp["Step Components (DestinationsStep, CopyStep, etc.)"]
  MQ["useMigrationQuery()"]
  MU["useMutation Hooks (useSaveDestinationsMutation, etc.)"]
  Streaming["performStreamingRequest() / CopyEvent Handler"]
  Locale["i18n Translation Catalogs (en.json, de.json, etc.)"]
  end

  subgraph BE["Backend REST & Service Space"]
  API["/api/v1/migration Endpoints"]
  MigrationService["MigrationService"]
  CopyRunner["Copy Command Runner"]
  CheckRunner["Source Check Service"]
  end

  MP --> StepCmp
  StepCmp --> MQ
  StepCmp --> MU
  MU --> API
  MQ --> API
  Streaming --> API
  API --> MigrationService
  MigrationService --> CopyRunner
  MigrationService --> CheckRunner
  StepCmp --> Locale
  
  API -- "MigrationState JSON" --> MQ
  MU -- "Mutation Requests" --> API
  API -- "Server-Sent Events Stream" --> Streaming
  Streaming -- "CopyEvent Stream" --> StepCmp

  style MP fill:none,stroke:#000,stroke-width:1px
  style StepCmp fill:none,stroke:#000,stroke-width:1px
  style MQ fill:none,stroke:#000,stroke-width:1px
  style MU fill:none,stroke:#000,stroke-width:1px
  style Streaming fill:none,stroke:#000,stroke-width:1px
  style API fill:none,stroke:#000,stroke-width:1px
  style MigrationService fill:none,stroke:#000,stroke-width:1px
```

- **MigrationPage** composes multiple step components visually guiding migration.
- Step components use `useMigrationQuery` to fetch current migration state.
- Step components invoke mutation hooks (e.g. save destinations, pause/resume, accept findings).
- The backend maintains migration state and runs commands triggered via API calls.
- Copy and check runners emit streaming event data, which frontend consumes for progress updates.
- Localized messages support text displayed dynamically in each step.

Sources: [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:1-188](), [src/frontend/src/locales/en.json:1-34]()

---

## 6. Natural Language to Code Entity Mapping

Title: "Migration Process Steps to Code Entities"

```mermaid
flowchart TD
  A["Natural Language Process Stage"] -->|Implemented by| B["React Component / Hook"]
  B -->|Invokes| C["API Route / Utility"]
  C -->|Processed by| D["Backend Service Subsystem"]

  A1["Source Checks"] --> B1["CheckSourceStep & runSourceChecks()"]
  B1 --> C1["POST /api/v1/migration/checks"]
  C1 --> D1["CheckRunner Service"]

  A2["Configure Destinations"] --> B2["DestinationsStep & useSaveDestinationsMutation()"]
  B2 --> C2["PUT /api/v1/migration/destinations"]
  C2 --> D2["MigrationService"]

  A3["Secret Key Verification"] --> B3["SecretKeyStep & useVerifySecretKeyMutation()"]
  B3 --> C3["POST /api/v1/migration/secret-key/verify"]
  C3 --> D3["MigrationService"]

  A4["Pause/Resume Changes"] --> B4["PauseStep & usePauseMutation()"]
  B4 --> C4["POST /api/v1/migration/pause"]
  C4 --> D4["MigrationService"]

  A5["Backup Data"] --> B5["BackupStep & useStepMutation()"]
  B5 --> C5["POST /api/v1/migration/backup"]
  C5 --> D5["Backup Command Handler"]

  A6["Copy Data & Progress"] --> B6["CopyStep & performStreamingRequest()"]
  B6 --> C6["POST /api/v1/migration/copy_*"]
  C6 --> D6["CopyRunner Service"]

  style A1 fill:none,stroke:#000,stroke-width:1px
  style A2 fill:none,stroke:#000,stroke-width:1px
  style A3 fill:none,stroke:#000,stroke-width:1px
  style A4 fill:none,stroke:#000,stroke-width:1px
  style A5 fill:none,stroke:#000,stroke-width:1px
  style A6 fill:none,stroke:#000,stroke-width:1px
```

This mapping highlights the correspondence between the user's mental model of migration stages, the components they interact with, the React Query data fetch and mutation hooks used, the precise backend REST endpoints invoked, and the backend services or command runners that perform the work.

Sources: [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:1-188](), [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx:1-215]()

---

## 7. Implementing Streaming Copy Progress

Frontend uses helper utilities to issue API calls that return Server-Sent Events or chunked JSON lines. This is integral for the steps copying databases and files.

- Each chunk represents a `CopyEvent`.
- The event is processed via an `onData` callback that updates internal React state with progress, errors, or required decisions.
- The `seq` property in events assists in ordering or reconnection if needed.
- `AbortController` is used to cancel the streaming if user aborts or navigates away.
- Backend includes the last event signaling end, error or report.

The React component renders progress bars, counters, and itemized lists dynamically updating from this stream.

Sources: [src/frontend/src/pages/SettingsPage/pages/MigrationPage/catalog.ts:1-176]()

---

## 8. Summary

The **Migration UI and API hooks subsystem** in Langflow:

- Provides a stepwise interactive React interface for migration.
- Uses React Query to structure and cache migration state and mutations.
- Implements streaming event processing to inform the user of long-running copy tasks.
- Integrates comprehensive localized copy for multi-language support.
- Follows a consistent pattern mapping natural language process steps to code components, hooks, API routes, and backend services.

Understanding this end-to-end flow aids development and troubleshooting of Langflow's instance migration features.

---

## References and Sources

- [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/steps.test.tsx:1-188]()
- [src/frontend/src/pages/SettingsPage/pages/MigrationPage/__tests__/page.test.tsx:1-215]()
- [src/frontend/src/pages/SettingsPage/pages/MigrationPage/catalog.ts:1-176]()
- [src/frontend/src/locales/en.json:1-34]()
- [src/frontend/src/locales/de.json:1-77]()
- [src/frontend/src/locales/ja.json:1-126]()
- [src/frontend/src/locales/pt.json:1-82]()
- [src/frontend/src/locales/es.json:1-81]()
- [src/frontend/src/locales/zh-Hans.json:1-151]()
- [src/frontend/src/locales/fr.json:1-80]()
- [src/frontend/src/locales/ko.json:1-124]()

---

