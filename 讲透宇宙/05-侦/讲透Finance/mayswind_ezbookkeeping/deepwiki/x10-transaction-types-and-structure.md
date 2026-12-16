<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction Types and Structure · fetched 2026-11-12 -->

# Transaction Types and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/api/transactions.go](pkg/api/transactions.go)
- [pkg/errs/transaction.go](pkg/errs/transaction.go)
- [pkg/errs/transaction_picture.go](pkg/errs/transaction_picture.go)
- [pkg/models/transaction.go](pkg/models/transaction.go)
- [pkg/services/transactions.go](pkg/services/transactions.go)
- [pkg/utils/datetimes.go](pkg/utils/datetimes.go)
- [pkg/utils/datetimes_test.go](pkg/utils/datetimes_test.go)
- [src/lib/category.ts](src/lib/category.ts)
- [src/lib/transaction.ts](src/lib/transaction.ts)
- [src/models/transaction.ts](src/models/transaction.ts)
- [src/models/transaction_category.ts](src/models/transaction_category.ts)
- [src/models/transaction_picture_info.ts](src/models/transaction_picture_info.ts)
- [src/views/desktop/categories/list/dialogs/EditDialog.vue](src/views/desktop/categories/list/dialogs/EditDialog.vue)
- [src/views/desktop/categories/list/dialogs/PresetDialog.vue](src/views/desktop/categories/list/dialogs/PresetDialog.vue)
- [src/views/mobile/categories/EditPage.vue](src/views/mobile/categories/EditPage.vue)
- [src/views/mobile/categories/PresetPage.vue](src/views/mobile/categories/PresetPage.vue)
- [src/views/mobile/settings/AccountFilterSettingsPage.vue](src/views/mobile/settings/AccountFilterSettingsPage.vue)
- [src/views/mobile/settings/CategoryFilterSettingsPage.vue](src/views/mobile/settings/CategoryFilterSettingsPage.vue)
- [src/views/mobile/settings/TransactionTagFilterSettingsPage.vue](src/views/mobile/settings/TransactionTagFilterSettingsPage.vue)
- [src/views/mobile/transactions/AmountFilterPage.vue](src/views/mobile/transactions/AmountFilterPage.vue)

</details>



This document describes the transaction data model in ezBookkeeping, focusing on the four user-facing transaction types: `Income`, `Expense`, `Transfer`, and `ModifyBalance`. It explains their mapping to database types, data structure, validation rules, and amount semantics. For operational details like CRUD and filtering, see related documentation sections [Transaction Service Layer (3.1.1)]() and [Transaction Filtering and Search (3.1.3)]().

---

## Overview

Transactions constitute the foundation for all financial recording in ezBookkeeping. The system defines four primary transaction types exposed to users — each representing a distinct accounting action. Internally, these map to five database transaction types to properly capture paired data structures (especially transfers).

Sources: [pkg/models/transaction.go:19-64]()

---

## Transaction Type Enumeration

### User-Facing Transaction Types (`TransactionType`)

ezBookkeeping exposes four transaction types for user interactions. These are defined in Go as `models.TransactionType` [pkg/models/transaction.go:19-28]():

| Enum Constant | Numeric Value | Description |
|---|---|---|
| `TRANSACTION_TYPE_MODIFY_BALANCE`| 1 | Adjust account balance (no income/expense) |
| `TRANSACTION_TYPE_INCOME` | 2 | Record money flowing into an account |
| `TRANSACTION_TYPE_EXPENSE` | 3 | Record money flowing out of an account |
| `TRANSACTION_TYPE_TRANSFER` | 4 | Move money between accounts (transfer) |

```mermaid
graph LR
  subgraph "pkg/models.TransactionType"
    UT_MB["models.TRANSACTION_TYPE_MODIFY_BALANCE_1"]
    UT_INC["models.TRANSACTION_TYPE_INCOME_2"]
    UT_EXP["models.TRANSACTION_TYPE_EXPENSE_3"]
    UT_TRF["models.TRANSACTION_TYPE_TRANSFER_4"]
  end
  
  subgraph "Business Purpose"
    P_MB[""Adjust account balance without income or expense""]
    P_INC[""Money inflow (Income)""]
    P_EXP[""Money outflow (Expense)""]
    P_TRF[""Money movement between accounts (Transfer)""]
  end
  
  UT_MB --> P_MB
  UT_INC --> P_INC
  UT_EXP --> P_EXP
  UT_TRF --> P_TRF
```

*Diagram: User-Facing Transaction Types and Mapping (Code Entity Space)*  
Sources: [pkg/models/transaction.go:19-28]()

### Frontend Transaction Types (`TransactionType` in TypeScript)

The frontend also defines a `TransactionType` enum in TypeScript [src/models/transaction.ts:7](), which mirrors the user-facing Go types.

```mermaid
graph LR
  subgraph "src/models/transaction.ts"
    TS_MB[""TransactionType.ModifyBalance (1)""]
    TS_INC[""TransactionType.Income (2)""]
    TS_EXP[""TransactionType.Expense (3)""]
    TS_TRF[""TransactionType.Transfer (4)""]
  end
  
  subgraph "User Interface Forms"
    UI_MB[""ModifyBalanceForm""]
    UI_INC[""IncomeForm""]
    UI_EXP[""ExpenseForm""]
    UI_TRF[""TransferForm""]
  end
  
  TS_MB --> UI_MB
  TS_INC --> UI_INC
  TS_EXP --> UI_EXP
  TS_TRF --> UI_TRF
```

*Diagram: Frontend Transaction Types and UI Forms*  
Sources: [src/models/transaction.ts:7]()

---

### Database Transaction Types (`TransactionDbType`)

For storage, transaction types have a more granular representation (`models.TransactionDbType`), especially for transfers which require two linked records [pkg/models/transaction.go:55-64]():

| Enum Constant | Numeric Value | Description |
|---|---|---|
| `TRANSACTION_DB_TYPE_MODIFY_BALANCE` | 1 | Balance modification transaction |
| `TRANSACTION_DB_TYPE_INCOME` | 2 | Income transaction |
| `TRANSACTION_DB_TYPE_EXPENSE` | 3 | Expense transaction |
| `TRANSACTION_DB_TYPE_TRANSFER_OUT` | 4 | Transfer debit in transfer |
| `TRANSACTION_DB_TYPE_TRANSFER_IN` | 5 | Transfer credit in paired transfer transaction|

User-facing transaction types convert to DB types via `ToTransactionDbType()` and back via `ToTransactionType()` [pkg/models/transaction.go:30-43](), [pkg/models/transaction.go:84-99]().

```mermaid
graph TB
  subgraph "pkg/models.TransactionType"
    UT_MB[""TRANSACTION_TYPE_MODIFY_BALANCE""]
    UT_INC[""TRANSACTION_TYPE_INCOME""]
    UT_EXP[""TRANSACTION_TYPE_EXPENSE""]
    UT_TRF[""TRANSACTION_TYPE_TRANSFER""]
  end

  subgraph "pkg/models.TransactionDbType"
    DB_MB[""TRANSACTION_DB_TYPE_MODIFY_BALANCE (1)""]
    DB_INC[""TRANSACTION_DB_TYPE_INCOME (2)""]
    DB_EXP[""TRANSACTION_DB_TYPE_EXPENSE (3)""]
    DB_TO[""TRANSACTION_DB_TYPE_TRANSFER_OUT (4)""]
    DB_TI[""TRANSACTION_DB_TYPE_TRANSFER_IN (5)""]
  end

  UT_MB -->|ToTransactionDbType| DB_MB
  UT_INC -->|ToTransactionDbType| DB_INC
  UT_EXP -->|ToTransactionDbType| DB_EXP
  UT_TRF -->|ToTransactionDbType| DB_TO
  UT_TRF -. "Service Layer creates paired" .-> DB_TI

  DB_MB -->|ToTransactionType| UT_MB
  DB_INC -->|ToTransactionType| UT_INC
  DB_EXP -->|ToTransactionType| UT_EXP
  DB_TO -->|ToTransactionType| UT_TRF
  DB_TI -->|ToTransactionType| UT_TRF
```

*Diagram: User and Database Transaction Type Conversion*  
Sources: [pkg/models/transaction.go:30-110]()

---

## Transaction Database Model and Structure

### Transaction Struct Overview

The core database structure is defined by the `models.Transaction` struct which includes fields covering identity, user association, type, timing, amounts, related transaction linkage, and metadata [pkg/models/transaction.go:127-149]().

| Field | Type | Details | Indexes / Notes |
|---|---|---|---|
| `TransactionId` | `int64` | Primary key, unique transaction ID | PK |
| `Uid` | `int64` | User ID owning the transaction | Multiple composite indexes |
| `Deleted` | `bool` | Soft delete flag | Indexed composite flags |
| `Type` | `TransactionDbType` | Database transaction type (1 to 5) | Indexed composite |
| `CategoryId` | `int64` | Transaction category ID | Indexed |
| `AccountId` | `int64` | Primary account involved | Indexed composite |
| `TransactionTime` | `int64` | Time sequence ID: (Unix seconds * 1000 + sequence) | Unique & indexed |
| `TimezoneUtcOffset` | `int16` | UTC offset in minutes | None |
| `Amount` | `int64` | Amount in smallest currency unit | None |
| `RelatedId` | `int64` | Linked transaction ID (for transfers) | None |
| `RelatedAccountId` | `int64` | Secondary account (for transfers) | None |
| `RelatedAccountAmount`| `int64` | Secondary account amount (for transfers) | None |
| `HideAmount` | `bool` | UI flag to hide amount display | None |
| `Comment` | `string` (255) | User comment | None |
| `GeoLongitude` | `float64` | Geolocation longitude | Indexed |
| `GeoLatitude` | `float64` | Geolocation latitude | Indexed |
| `CreatedIp` | `string` | IPv4/IPv6 address origin IP | None |
| `ScheduledCreated` | `bool` | True if created from scheduled transaction | None |
| `CreatedUnixTime` | `int64` | Transaction creation timestamp | None |
| `UpdatedUnixTime` | `int64` | Last updated timestamp | None |
| `DeletedUnixTime` | `int64` | Deletion timestamp | None |

Sources: [pkg/models/transaction.go:127-149]()

### Frontend Transaction Model

The frontend `src/models/transaction.ts` defines the `Transaction` class [src/models/transaction.ts:15-33]() which represents a transaction for display and interaction. It includes fields like `id`, `timeSequenceId`, `type`, `sourceAccountId`, `destinationAccountId`, `sourceAmount`, `destinationAmount`, `tagIds`, `comment`, and `editable`. It also includes properties for associated data like `pictures`, `geoLocation`, `category`, `sourceAccount`, `destinationAccount`, and `tags` which are populated for display purposes [src/models/transaction.ts:34-40]().

Sources: [src/models/transaction.ts:15-40]()

---

### Transaction Time Sequence ID

`TransactionTime` is a specialized field designed to uniquely order transactions at sub-second resolution:

```
TransactionTime = (UnixTimeInSeconds * 1000) + sequenceCounter
```

- `UnixTimeInSeconds` is the standard Unix time.
- `sequenceCounter` ranges 0–999, allowing up to 1000 transactions per second without collisions.

This ensures strict chronological ordering and uniqueness crucial for financial operation ordering and display [pkg/models/transaction.go:134](), [pkg/services/transactions.go:55]().

Sources: [pkg/models/transaction.go:134](), [pkg/services/transactions.go:55]()

---

## Related Transactions: Transfer Pairs

Transfer transactions are internally represented as two linked `Transaction` records for debit and credit accounts.

### Transfer Transaction Pair Structure

When a transfer transaction is created:
- The service layer generates two `models.Transaction` instances internally:
  - One with type `TRANSACTION_DB_TYPE_TRANSFER_OUT` (debit from source account).
  - One with type `TRANSACTION_DB_TYPE_TRANSFER_IN` (credit to destination account).
- Each transaction's `RelatedId` references the other's `TransactionId`.
- `RelatedAccountId` links to the paired account.
- Amounts may differ if currency exchange or adjustments are involved.

```mermaid
graph TB
  subgraph "api.TransactionsApi"
    TA_TCH[""TransactionCreateHandler""]
  end
  
  subgraph "models.Transaction Instances"
    TO[""Type: TRANSACTION_DB_TYPE_TRANSFER_OUT<br>AccountId: Source<br>Amount: SourceAmount<br>RelatedId: ID of TI<br>RelatedAccountId: Destination""]
    TI[""Type: TRANSACTION_DB_TYPE_TRANSFER_IN<br>AccountId: Destination<br>Amount: DestinationAmount<br>RelatedId: ID of TO<br>RelatedAccountId: Source""]
  end
  
  TA_TCH --> TO
  TA_TCH --> TI
  
  TO -.->|RelatedId points to| TI
  TI -.->|RelatedId points to| TO
```

*Diagram: Transfer Transaction Pair With Cross-Referencing*

Sources: [pkg/api/transactions.go:1-63](), [pkg/models/transaction.go:137-139]()

---

## Amount Semantics by Transaction Type

### Impact on Account Balances

The meaning of `Amount`, `RelatedAccountAmount`, and their effect on accounts varies by transaction type. When computing account balances or statements in `services.TransactionService`, the system behaves as follows [pkg/services/transactions.go:146-159]():

| Transaction DB Type | Effect on `AccountId` Balance | Effect on `RelatedAccountId` Balance |
|---|---|---|
| `MODIFY_BALANCE` (1) | Add `RelatedAccountAmount` | Not applicable |
| `INCOME` (2) | Add `Amount` | N/A |
| `EXPENSE` (3) | Subtract `Amount` | N/A |
| `TRANSFER_OUT` (4) | Subtract `Amount` | Paired `TRANSFER_IN` adds `RelatedAccountAmount` |
| `TRANSFER_IN` (5) | Add `Amount` | N/A (Handled via paired `TRANSFER_OUT`) |

Sources: [pkg/services/transactions.go:146-159]()

---

### Special Case: `MODIFY_BALANCE`

The `MODIFY_BALANCE` transaction type directly alters an account's balance without treating it as income or expense.

- `RelatedAccountAmount` carries the adjustment value.
- `Amount` is unused in normal balance calculations.
- Enforced to not set category or change account ID after creation due to business logic constraints.
- It is useful for balance corrections or initial balance setups [pkg/services/transactions.go:146-147](), [pkg/errs/transaction.go:15-17](), [pkg/errs/transaction.go:36]()

Sources: [pkg/services/transactions.go:146-147](), [pkg/errs/transaction.go:15-17](), [pkg/errs/transaction.go:36]()

---

## Validation and Constraints

### Balance Modification Transactions

`MODIFY_BALANCE` transactions are tightly constrained:
- Must not set `CategoryId` [pkg/errs/transaction.go:15]().
- Cannot change `AccountId` after creation [pkg/errs/transaction.go:16]().
- Cannot modify `TransactionTime` after creation [pkg/errs/transaction.go:36]().
- Cannot add if other transaction exists in the account [pkg/errs/transaction.go:17]().

Sources: [pkg/errs/transaction.go:15-17](), [pkg/errs/transaction.go:36]()

---

### Transfer Transaction Rules

When creating transfer transactions, these rules apply:
- `SourceAccountId` and `DestinationAccountId` cannot be equal [pkg/errs/transaction.go:10]().
- For accounts of the same currency, `SourceAmount` must equal `DestinationAmount` [pkg/errs/transaction.go:11]().
- Transfer amounts cannot be less than zero [pkg/errs/transaction.go:37]().
- Cannot move transactions between accounts with different currencies [pkg/errs/transaction.go:40]().

Sources: [pkg/errs/transaction.go:10-11](), [pkg/errs/transaction.go:37](), [pkg/errs/transaction.go:40]()

---

### Tags and Pictures Limits

To avoid excessive data footprint:
- Transactions can have up to 10 tags (`MaximumTagsCountOfTransaction`) [pkg/models/transaction.go:16]().
- Transactions can have up to 10 pictures (`MaximumPicturesCountOfTransaction`) [pkg/models/transaction.go:17]().
- The `TransactionPicturesApi` enforces limits on picture file size and type [pkg/errs/transaction_picture.go:12-13]().

Sources: [pkg/models/transaction.go:16-17](), [pkg/errs/transaction.go:23-24](), [pkg/errs/transaction_picture.go:12-13]()

---

### Amount Limits

All transaction amounts must lie within a strict range:
- Minimum: `-999,999,999,999,999` (`MinimumTransactionAmount`) [pkg/models/transaction.go:14]()
- Maximum: `999,999,999,999,999` (`MaximumTransactionAmount`) [pkg/models/transaction.go:15]()

Sources: [pkg/models/transaction.go:14-15]()

---

## Summary Diagram: Transaction Types to Structures and Validation

```mermaid
graph TB
  subgraph "api.TransactionsApi"
    A[""TransactionCreateHandler""]
  end

  subgraph "models.TransactionType"
    TMB[""TRANSACTION_TYPE_MODIFY_BALANCE""]
    TINC[""TRANSACTION_TYPE_INCOME""]
    TEXP[""TRANSACTION_TYPE_EXPENSE""]
    TTRF[""TRANSACTION_TYPE_TRANSFER""]
  end

  subgraph "models.Transaction Db Types"
    DB_MB[""TRANSACTION_DB_TYPE_MODIFY_BALANCE (1)""]
    DB_INC[""TRANSACTION_DB_TYPE_INCOME (2)""]
    DB_EXP[""TRANSACTION_DB_TYPE_EXPENSE (3)""]
    DB_TO[""TRANSACTION_DB_TYPE_TRANSFER_OUT (4)""]
    DB_TI[""TRANSACTION_DB_TYPE_TRANSFER_IN (5)""]
  end

  subgraph "Validation Rules & errs"
    V_BALANCE[""Balance Modifications Restrictions""]
    V_TRANSFER[""Transfer Validation Rules""]
    V_LIMITS[""Tag & Picture Limits, Amount Bounds""]
  end

  A -->|Creates| TMB
  A -->|Creates| TINC
  A -->|Creates| TEXP
  A -->|Creates| TTRF

  TMB -->|Maps To DB| DB_MB
  TINC -->|Maps To DB| DB_INC
  TEXP -->|Maps To DB| DB_EXP
  TTRF -->|Maps To DB| DB_TO & DB_TI

  DB_MB -->|Enforces| V_BALANCE
  DB_TO & DB_TI -->|Enforces| V_TRANSFER

  TMB & TINC & TEXP & TTRF -->|Enforces| V_LIMITS
```

*Diagram: End-to-End Transaction Types, Database Representation, and Validation*

Sources:  
- [pkg/models/transaction.go:14-149]()  
- [pkg/services/transactions.go:24-163]()  
- [pkg/api/transactions.go:1-63]()  
- [pkg/errs/transaction.go:5-50]()

---

