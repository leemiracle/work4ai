<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction Service Layer · fetched 2026-11-12 -->

# Transaction Service Layer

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
- [src/models/transaction.ts](src/models/transaction.ts)

</details>



## Purpose and Scope

The Transaction Service Layer implements the core business logic for transaction management in ezBookkeeping. This layer sits between the API handlers and the data access layer, enforcing business rules, validation constraints, and coordinating operations across multiple domain services including accounts, categories, tags, and pictures. It is responsible for maintaining data integrity during complex operations like transfers and balance modifications.

This LEAF page documents the `TransactionService` implementation, its key validation rules, the use of database transactions (via the `DoTransaction` pattern), handling of pagination for transaction queries, and coordination with related services. It also covers integration with UUID generation and file/object storage for transaction pictures.

Sources: [pkg/services/transactions.go:1-40]()

---

## Architectural Position

The `TransactionService` acts as the central coordinator in the backend service layer, bridging API requests to underlying persistent models and services. It ensures proper data flow consistency and business rules enforcement by interacting with:

- The user data database shard responsible for a particular user (`UserDataDB`) using the Xorm ORM.
- The internal UUID generator for generating new unique transaction IDs.
- Related domain services: accounts, categories, tags, and transaction pictures.
- Object storage for transaction picture files.

Below is a high-level diagram mapping from natural language system components to specific Go code entities and files:

### Code Entity Relationship Diagram

```mermaid
graph TB
    subgraph "API Layer (Request Handling)"
        TransactionsApi["api.TransactionsApi"]
        TransactionPicturesApi["api.TransactionPicturesApi"]
    end
    
    subgraph "Service Layer (Business Logic)"
        TransactionService["services.TransactionService"]
        AccountService["services.AccountService"]
        CategoryService["services.TransactionCategoryService"]
        TagService["services.TransactionTagService"]
        PictureService["services.TransactionPictureService"]
    end
    
    subgraph "Data Access Layer (Persistence)"
        UserDataDB["datastore.UserDataDB"]
        Xorm["xorm.Engine"]
        ObjectStorage["storage.ObjectStorage"]
    end
    
    subgraph "Models (Data Entities)"
        Transaction["models.Transaction"]
        PictureInfo["models.TransactionPictureInfo"]
    end
    
    TransactionsApi -->|"calls"| TransactionService
    TransactionPicturesApi -->|"calls"| PictureService
    TransactionService -->|"validates via"| AccountService
    TransactionService -->|"validates via"| CategoryService
    TransactionService -->|"manages via"| TagService
    TransactionService -->|"DoTransaction()"| UserDataDB
    PictureService -->|"manages info in"| UserDataDB
    PictureService -->|"stores files in"| ObjectStorage
    UserDataDB -->|"executes via"| Xorm
    Xorm -->|"CRUD"| Transaction
    Xorm -->|"CRUD"| PictureInfo
```

Sources: [pkg/services/transactions.go:23-39](), [pkg/api/transactions.go:31-62](), [pkg/models/transaction.go:127-149]()

---

## TransactionService Component

### Service Structure

The `TransactionService` is a singleton struct that embeds other base service structs to gain database access and UUID generation. It utilizes the `ServiceUsingDB` interface to provide user-specific database shards (via `UserDataDB(uid)`), and the `ServiceUsingUuid` interface to generate unique IDs.

```mermaid
graph LR
    TransactionService["TransactionService"] --> ServiceUsingDB["ServiceUsingDB"]
    TransactionService --> ServiceUsingUuid["ServiceUsingUuid"]
    ServiceUsingDB --> Container1["datastore.Container"]
    ServiceUsingUuid --> Container2["uuid.Container"]
    
    subgraph "Base Capabilities"
        ServiceUsingDB -.->|"provides"| UserDataDB["UserDataDB(uid)"]
        ServiceUsingUuid -.->|"provides"| GenerateUuid["GenerateUuid(uuidType)"]
    end
```

| Component | Type | Purpose |
|-----------|------|---------|
| `ServiceUsingDB` | Embedded struct | Provides `UserDataDB(uid)` for obtaining a database session scoped to a user shard. |
| `ServiceUsingUuid` | Embedded struct | Provides mechanism to generate 63-bit UUIDs internally. |
| `Transactions` | Singleton | Global instance of `TransactionService` initialized with database and UUID containers. [pkg/services/transactions.go:31-40]() |

Sources: [pkg/services/transactions.go:24-40]()

---

## Database Transaction Pattern (DoTransaction)

All write operations involving transactions perform multiple related database updates in a single atomic transaction. This is achieved using the `DoTransaction` method provided by the Xorm database session.

Typical sequence for write operations:
- Begin transaction session (`sess`).
- Execute inserts/updates/deletes for `Transaction` records, associated tags, and account balance adjustments.
- Commit if no errors, or rollback on errors.

This pattern prevents partial writes and maintains consistency especially for compound transaction types such as transfers (which involve dual transaction entries and multiple account updates).

### Sequence Diagram of Transaction Write Flow

```mermaid
sequenceDiagram
    participant API as "TransactionsApi"
    participant Service as "TransactionService"
    participant DB as "UserDataDB"
    participant Session as "xorm.Session"
    
    API->>Service: "Invoke transaction write (create/modify/delete)"
    Service->>Service: "Validate business rules and accounts/categories"
    Service->>DB: "UserDataDB(uid).DoTransaction()"
    DB->>Session: "Begin transaction session"
    Service->>Session: "Insert/Update Transaction, TagIndex, Account balances"
    Session->>DB: "Commit transaction"
    DB->>Service: "Result success/failure"
    Service->>API: "Return result or error"
```

Sources: [pkg/services/transactions.go:1-176](), [pkg/api/transactions.go:1-181]()

---

## Transaction Identification (UUID)

Transaction identifiers are 63-bit integers generated locally via a UUID container.
- Generated by calls using the embedded UUID generator.
- Used when creating new transactions or transaction pictures to ensure uniqueness.

This avoids relying on database auto-increment IDs and facilitates distributed ID generation.

Sources: [pkg/services/transactions.go:31-40]()

---

## CRUD Operations and Validation

### Validation Rules

The service layer enforces strict validations to ensure financial data integrity and logical consistency. Validations are applied both at API input binding level and within service logic.

| Validation Rule | Location / Reference | Related Error |
|-----------------|----------------------|---------------|
| User ID validity check (must be >0) | `GetTotalTransactionCountByUid` [pkg/services/transactions.go:43-46]() | `ErrUserIdInvalid` [pkg/services/transactions.go:45]() |
| Transaction type correctness (`TransactionDbType` vs `TransactionType`) | `models.TransactionType.ToTransactionDbType()` [pkg/models/transaction.go:31-43]() | `ErrTransactionTypeInvalid` [pkg/models/transaction.go:41]() |
| Source and destination accounts must differ for transfers | Business logic in service methods | `ErrTransactionSourceAndDestinationIdCannotBeEqual` [pkg/errs/transaction.go:10]() |
| Tag count limit (max 10 tags per transaction) | `MaximumTagsCountOfTransaction` [pkg/models/transaction.go:16]() | `ErrTransactionHasTooManyTags` [pkg/errs/transaction.go:30]() |
| Picture count limit (max 10 pictures per transaction) | `MaximumPicturesCountOfTransaction` [pkg/models/transaction.go:17]() | `ErrTransactionHasTooManyPictures` [pkg/errs/transaction.go:31]() |
| Cannot add/modify transactions of hidden or parent accounts | Service and API validation | `ErrCannotAddTransactionToHiddenAccount`, etc. [pkg/errs/transaction.go:18-23]() |
| Picture file size constraints on upload | API handler checks | `ErrExceedMaxTransactionPictureFileSize` [pkg/errs/transaction_picture.go:13]() |
| Transfer amount sign restrictions | Service-side validation | `ErrTransferTransactionAmountCannotBeLessThanZero` [pkg/errs/transaction.go:37]() |

Detailed validation errors are enumerated in the transaction error package.

Sources: [pkg/services/transactions.go:43-51](), [pkg/models/transaction.go:16-17](), [pkg/models/transaction.go:31-43](), [pkg/errs/transaction.go:6-47](), [pkg/errs/transaction_picture.go:6-14]()

---

### Paginated Query Pattern

Transaction queries use cursor-based pagination anchored on `maxTransactionTime` to enable efficient loading of data in time descending order.
- Method `GetTransactionsByMaxTime` is the fundamental query primitive accepting filters and pagination parameters.
- Wrapper methods iterate backward through transaction timestamps, accumulating pages until the requested count or end is reached.
- This enables efficient incremental loading of large transaction sets without OFFSET.

Example call chain for loading transaction pages by max time:

```mermaid
graph TD
    API["TransactionListHandler"] -->|"maxTime, count"| Service["GetTransactionsByMaxTime"]
    Service --> Condition["Where('uid=? AND deleted=?', uid, false)"]
    Condition --> TimeFilter["And('transaction_time<=?', maxTransactionTime)"]
    TimeFilter --> Query["Xorm Query with Limit(count) & Order Desc"]
```

Sources: [pkg/services/transactions.go:53-104](), [pkg/api/transactions.go:117-181]()

---

## Statistics and Aggregation

The transaction service includes methods for aggregate financial statistics and account statement generation:
- **Total Count:** `GetTotalTransactionCountByUid` returns the number of transactions for a user excluding deleted records [pkg/services/transactions.go:43-51]().
- **Account Statements with balances:** `GetAllTransactionsInOneAccountWithAccountBalanceByMaxTime` retrieves transactions and simultaneously computes opening balances, inflows, outflows, and running balances [pkg/services/transactions.go:107-176]().
- Balances are calculated precisely using `math/big.Int` to avoid overflow and floating-point issues [pkg/services/transactions.go:137-176]().

Transaction amounts affect balances based on the transaction type:

| TransactionDbType | Balance Operation |
|-------------------|-------------------|
| `ModifyBalance` | Add `RelatedAccountAmount` [pkg/services/transactions.go:146-147]() |
| `Income` | Add `Amount` [pkg/services/transactions.go:148-149]() |
| `Expense` | Subtract `Amount` [pkg/services/transactions.go:150-151]() |
| `TransferOut` | Subtract `Amount` [pkg/services/transactions.go:152-153]() |
| `TransferIn` | Add `Amount` [pkg/services/transactions.go:154-155]() |

Incorrect or unrecognized types raise errors during aggregation [pkg/services/transactions.go:156-159]().

Sources: [pkg/services/transactions.go:43-176](), [pkg/models/transaction.go:54-64]()

---

## Transaction Type Mapping

ezBookkeeping distinguishes between user-facing transaction types and internal DB representation types:

| User-Facing Type | Internal DB Types | Description |
|------------------|-------------------|-------------|
| `TRANSACTION_TYPE_MODIFY_BALANCE` | `TRANSACTION_DB_TYPE_MODIFY_BALANCE` [pkg/models/transaction.go:32-33]() | Direct balance adjustment. |
| `TRANSACTION_TYPE_INCOME` | `TRANSACTION_DB_TYPE_INCOME` [pkg/models/transaction.go:36-37]() | Positive inflow transaction. |
| `TRANSACTION_TYPE_EXPENSE` | `TRANSACTION_DB_TYPE_EXPENSE` [pkg/models/transaction.go:34-35]() | Expense transaction reducing balance. |
| `TRANSACTION_TYPE_TRANSFER` | `TRANSACTION_DB_TYPE_TRANSFER_OUT` and `TRANSFER_IN` [pkg/models/transaction.go:38-39](), [pkg/models/transaction.go:92-95]() | Dual entries for source and destination accounts. |

This mapping is implemented in `TransactionType.ToTransactionDbType()` and inversely in `TransactionDbType.ToTransactionType()` methods. Transfers are split into two opposite DB entries with types Transfer Out and Transfer In.

Sources: [pkg/models/transaction.go:19-99]()

---

## Error Handling

Errors are classified into transaction errors and transaction picture errors, each defined with semantic error codes and HTTP status mappings.

| Error Code | HTTP Status | Description | Location |
|------------|-------------|-------------|----------|
| `ErrTransactionIdInvalid` | 400 | Invalid transaction ID. | [pkg/errs/transaction.go:7]() |
| `ErrTransactionNotFound` | 400 | Transaction not found. | [pkg/errs/transaction.go:8]() |
| `ErrTransactionTypeInvalid` | 400 | Invalid transaction type. | [pkg/errs/transaction.go:9]() |
| `ErrTooMuchTransactionInOneSecond` | 400 | Rate limit exceeded for transactions. | [pkg/errs/transaction.go:14]() |
| `ErrTransactionPictureIdInvalid` | 400 | Invalid transaction picture ID. | [pkg/errs/transaction_picture.go:7]() |
| `ErrTransactionPictureNotFound` | 400 | Picture metadata not found. | [pkg/errs/transaction_picture.go:8]() |
| `ErrTransactionPictureNoExists` | 404 | Picture file missing. | [pkg/errs/transaction_picture.go:11]() |

The errors are created with descriptive messages and used consistently across the API and service layers.

Sources: [pkg/errs/transaction.go:6-47](), [pkg/errs/transaction_picture.go:6-14]()

---

# Summary

The Transaction Service Layer in ezBookkeeping implements critical business logic enforcing transaction correctness, executing atomic database transactions, coordinating with supporting services for accounts, categories, tags and pictures, and managing transaction identifiers via internal UUIDs. Its design supports complex financial operations (such as transfers and balance modifications), pagination of large dataset queries, and attachment management backed by flexible object storage solutions. Combined with rigorous validation and error handling, this layer ensures consistent and reliable financial data operations within the system.

Sources: [pkg/services/transactions.go:1-176](), [pkg/api/transactions.go:1-181](), [pkg/models/transaction.go:1-157](), [pkg/errs/transaction.go:1-47](), [pkg/errs/transaction_picture.go:1-14]()

---

