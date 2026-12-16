<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 7 Data Management & Utilities · fetched 2026-11-12 -->

# Data Management & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Reconcile.test.tsx](packages/desktop-client/src/components/accounts/Reconcile.test.tsx)
- [packages/desktop-client/src/components/accounts/Reconcile.tsx](packages/desktop-client/src/components/accounts/Reconcile.tsx)
- [packages/desktop-client/src/components/settings/Currency.tsx](packages/desktop-client/src/components/settings/Currency.tsx)
- [packages/desktop-client/src/hooks/useFormat.ts](packages/desktop-client/src/hooks/useFormat.ts)
- [packages/desktop-client/src/hooks/useGlobalPref.ts](packages/desktop-client/src/hooks/useGlobalPref.ts)
- [packages/desktop-client/src/hooks/useMetadataPref.ts](packages/desktop-client/src/hooks/useMetadataPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPref.ts](packages/desktop-client/src/hooks/useSyncedPref.ts)
- [packages/desktop-client/src/hooks/useSyncedPrefs.ts](packages/desktop-client/src/hooks/useSyncedPrefs.ts)
- [packages/desktop-client/src/prefs/prefsSlice.ts](packages/desktop-client/src/prefs/prefsSlice.ts)
- [packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql](packages/loot-core/migrations/1759842823172_add_isGlobal_to_preferences.sql)
- [packages/loot-core/src/server/preferences/app.ts](packages/loot-core/src/server/preferences/app.ts)
- [packages/loot-core/src/shared/arithmetic.test.ts](packages/loot-core/src/shared/arithmetic.test.ts)
- [packages/loot-core/src/shared/arithmetic.ts](packages/loot-core/src/shared/arithmetic.ts)
- [packages/loot-core/src/shared/currencies.ts](packages/loot-core/src/shared/currencies.ts)
- [packages/loot-core/src/shared/util.test.ts](packages/loot-core/src/shared/util.test.ts)
- [packages/loot-core/src/shared/util.ts](packages/loot-core/src/shared/util.ts)
- [upcoming-release-notes/add-uyu-currency.md](upcoming-release-notes/add-uyu-currency.md)
- [upcoming-release-notes/ils-currency-added.md](upcoming-release-notes/ils-currency-added.md)

</details>



This page documents Actual's data management layer, including budget file structure, preference systems, currency/number formatting, and data transformation utilities. For information about how data is synchronized across devices, see [Synchronization & Cloud Storage](#2.3). For database operations, see [Database Layer & Operations](#2.5).

## Overview

Actual manages several categories of data with distinct storage mechanisms and scopes:

- **Budget Files**: SQLite databases packaged with metadata.
- **Preferences**: Four-tier preference system (synced, local, global, metadata).
- **Formatting Utilities**: Currency, number display, and arithmetic evaluation logic.
- **Data Transformations**: Entity serialization/deserialization and importer mappings.
- **Internationalization (i18n)**: Localization of the UI and data formatting.

---

## Budget File Operations

Budget files in Actual consist of two core components packaged together: a SQLite database and a metadata file. The system provides operations for creating, importing, exporting, and managing these files.

For details, see [Budget File Operations](#7.1).

### File Structure

**Budget File Components**
```mermaid
graph LR
    BF["Budget File<br/>(zip archive)"]
    DB["db.sqlite<br/>(SQLite database)"]
    META["metadata.json<br/>(MetadataPrefs)"]
    
    BF --> DB
    BF --> META
    
    DB --> TABLES["Tables:<br/>transactions<br/>accounts<br/>categories<br/>..."]
    DB --> KV["kvcache tables<br/>(cleared on export)"]
    
    META --> PROPS["Properties:<br/>id<br/>budgetName<br/>cloudFileId<br/>groupId<br/>encryptKeyId<br/>resetClock"]
```

Sources: [packages/loot-core/src/server/preferences/app.ts:207-223](), [packages/loot-core/src/server/preferences/app.ts:145-205]()

---

## Preferences System

Actual uses a four-tier preference system with different storage locations and synchronization behaviors. This ensures that UI state remains local while critical budget settings are shared across devices.

For details, see [Preferences System](#7.2).

### Preference Types

| Type | Storage | Scope | Sync | Example Usage |
|------|---------|-------|------|---------------|
| **SyncedPrefs** | SQLite `preferences` table | Per budget | Yes (CRDT) | `numberFormat`, `defaultCurrencyCode` |
| **LocalPrefs** | Browser `localStorage` | Per device | No | `ui.showClosedAccounts`, sidebar width |
| **GlobalPrefs** | `asyncStorage` (indexedDB/JSON) | All budgets | No | `theme`, `language`, `documentDir` |
| **MetadataPrefs** | `metadata.json` | Per budget | File upload | `budgetName`, `cloudFileId`, `encryptKeyId` |

The `PreferencesHandlers` in `loot-core` manage the persistence of these settings across the client-server boundary [packages/loot-core/src/server/preferences/app.ts:19-27]().

Sources: [packages/loot-core/src/server/preferences/app.ts:47-77](), [packages/loot-core/src/server/preferences/app.ts:79-143](), [packages/loot-core/src/server/preferences/app.ts:145-205](), [packages/desktop-client/src/hooks/useSyncedPref.ts:12-29]()

---

## Currency & Number Formatting

Actual provides a flexible formatting system supporting multiple number formats and 40+ global currencies. It handles the conversion between human-readable strings and the internal integer representation.

For details, see [Currency & Number Formatting](#7.3).

### Arithmetic Evaluation
Actual includes an arithmetic parser that allows users to perform calculations directly in amount fields. The `evalArithmetic` function safely processes these strings [packages/loot-core/src/shared/arithmetic.ts:151-170]().

**Arithmetic Parser Flow**
```mermaid
graph TD
    IN["User Input String<br/>(e.g. '100 + 25.50')"]
    PARSE["parse()<br/>[arithmetic.ts:123]"]
    AST["AstNode<br/>(OperatorNode)"]
    EVAL["evaluate()<br/>[arithmetic.ts:128]"]
    UTIL["currencyToAmount()<br/>[util.ts:262]"]
    OUT["Internal Integer<br/>(e.g. 12550)"]

    IN --> PARSE
    PARSE --> AST
    AST --> EVAL
    EVAL --> UTIL
    UTIL --> OUT
```

Sources: [packages/loot-core/src/shared/arithmetic.ts:102-121](), [packages/loot-core/src/shared/arithmetic.ts:151-170](), [packages/loot-core/src/shared/util.ts:262-262]()

### Number & Currency Config
The system supports international standards including `comma-dot`, `dot-comma`, `space-comma`, and `apostrophe-dot` [packages/loot-core/src/shared/util.ts:264-271](). Currencies define their own `decimalPlaces` and `symbolFirst` properties [packages/loot-core/src/shared/currencies.ts:3-10]().

Sources: [packages/loot-core/src/shared/currencies.ts:22-72](), [packages/desktop-client/src/components/settings/Currency.tsx:107-116](), [packages/desktop-client/src/hooks/useFormat.ts:110-218]()

---

## Data Model Transformations

Data transformations are used to map internal SQLite entities to external API formats or to handle imports from other software.

For details, see [Data Model Transformations](#7.4).

### Entity Mapping
The `useFormat` hook bridges the gap between raw database integers and UI-ready strings, applying currency symbols and thousand separators based on user preferences [packages/desktop-client/src/hooks/useFormat.ts:166-218]().

Sources: [packages/desktop-client/src/hooks/useFormat.ts:42-108](), [packages/loot-core/src/shared/util.ts:220-244]()

---

## Utility Functions

Actual maintains a suite of shared utilities in `packages/loot-core/src/shared/util.ts` for common data operations like diffing, grouping, and array manipulation.

For details, see [Utility Functions](#7.5).

### Common Data Utilities

| Function | File Path | Purpose |
|----------|-----------|---------|
| `getChangedValues` | [packages/loot-core/src/shared/util.ts:11]() | Diffs two objects to find modified fields for DB updates. |
| `applyChanges` | [packages/loot-core/src/shared/util.ts:56]() | Applies a `Diff` (added/updated/deleted) to an array. |
| `groupById` | [packages/loot-core/src/shared/util.ts:156]() | Converts an array of entities into a keyed object. |
| `reapplyThousandSeparators` | [packages/loot-core/src/shared/util.ts:220]() | Formats a string with thousand separators based on preferences. |

Sources: [packages/loot-core/src/shared/util.ts:7-168](), [packages/loot-core/src/shared/util.ts:220-262]()

---

## Internationalization (i18n)

Actual uses `react-i18next` for UI localization. Translations are managed via Weblate and integrated into the application through the `useTranslation` hook and `<Trans>` component.

For details, see [Internationalization (i18n)](#7.6).

Sources: [packages/desktop-client/src/components/settings/Currency.tsx:17-73](), [packages/desktop-client/src/components/accounts/Reconcile.tsx:1-19]()

---

