<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 4 Data Layer · fetched 2026-11-12 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/data/db.dart](lib/data/db.dart)
- [lib/data/db.g.dart](lib/data/db.g.dart)
- [lib/data/repositories/category_repository.dart](lib/data/repositories/category_repository.dart)
- [lib/data/repositories/cloud/cloud_category_repository.dart](lib/data/repositories/cloud/cloud_category_repository.dart)
- [lib/data/repositories/cloud/cloud_repository.dart](lib/data/repositories/cloud/cloud_repository.dart)
- [lib/data/repositories/local/local_category_repository.dart](lib/data/repositories/local/local_category_repository.dart)
- [lib/data/repositories/local/local_repository.dart](lib/data/repositories/local/local_repository.dart)

</details>



## Purpose and Scope

The Data Layer provides the persistence and data access foundation for BeeCount. It encompasses the database schema, ORM abstractions, and repository pattern implementations that enable dual-mode operation (local SQLite vs cloud Supabase). This layer handles all CRUD operations, data migrations, reactive streams, and the abstraction that allows the application to switch between local and cloud storage at runtime.

For state management providers that consume this layer, see [Application Architecture](#3). For cloud synchronization details, see [Cloud Synchronization](#7).

---

## Database Schema Overview

BeeCount uses a relational database with **14 tables** organized around financial entities and supporting features. The schema is currently at **version 14** and uses Drift ORM for SQLite on local mode and Supabase PostgreSQL for cloud mode.

### Core Financial Tables

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `ledgers` | Multi-ledger support, independent account books | `id`, `name`, `currency`, `type` (personal/shared) |
| `accounts` | Financial accounts (cash, card, bank) | `id`, `name`, `type`, `currency`, `initialBalance` |
| `categories` | Hierarchical expense/income categories | `id`, `name`, `kind`, `icon`, `parentId`, `level` (1 or 2) |
| `transactions` | Individual financial transactions | `id`, `ledgerId`, `type`, `amount`, `categoryId`, `accountId`, `toAccountId`, `happenedAt` |

### Extended Feature Tables

| Table | Purpose |
|-------|---------|
| `recurring_transactions` | Templates for recurring bills with frequency rules |
| `budgets` | Monthly/weekly/yearly budget limits by category or total |
| `tags` | User-defined labels for transactions |
| `transaction_tags` | Many-to-many mapping between transactions and tags |
| `transaction_attachments` | Images/documents linked to transactions |

### AI and Conversation Tables

| Table | Purpose |
|-------|---------|
| `conversations` | AI chat conversation sessions |
| `messages` | Individual messages in conversations with role (user/assistant) |

**Database Schema Entity-Relationship Diagram**

```mermaid
erDiagram
    Ledgers ||--o{ Transactions : "contains"
    Ledgers ||--o{ Accounts : "has"
    Ledgers ||--o{ RecurringTransactions : "has"
    Ledgers ||--o{ Budgets : "has"
    
    Categories ||--o{ Categories : "parent_of"
    Categories ||--o{ Transactions : "categorizes"
    Categories ||--o{ Budgets : "limits"
    
    Accounts ||--o{ Transactions : "from_account"
    Accounts ||--o{ Transactions : "to_account"
    
    Transactions ||--o{ TransactionTags : "has"
    Transactions ||--o{ TransactionAttachments : "has"
    Tags ||--o{ TransactionTags : "tagged"
    
    Conversations ||--o{ Messages : "contains"
    Messages }o--|| Transactions : "references"
    
    Ledgers {
        int id PK
        string name
        string currency
        string type
        datetime created_at
    }
    
    Accounts {
        int id PK
        int ledger_id FK
        string name
        string type
        string currency
        double initial_balance
    }
    
    Categories {
        int id PK
        string name
        string kind
        string icon
        int sort_order
        int parent_id FK
        int level
        string icon_type
    }
    
    Transactions {
        int id PK
        int ledger_id FK
        string type
        double amount
        int category_id FK
        int account_id FK
        int to_account_id FK
        datetime happened_at
        string note
        int recurring_id FK
    }
    
    Tags {
        int id PK
        string name
        string color
        int sort_order
    }
    
    Budgets {
        int id PK
        int ledger_id FK
        string type
        int category_id FK
        double amount
        string period
        int start_day
    }
```

Sources: [lib/data/db.dart:16-180]()

---

## ORM Layer: Drift

BeeCount uses **Drift** (formerly Moor) as its type-safe ORM for SQLite operations. The `BeeDatabase` class extends `_$BeeDatabase` (generated code) and defines the schema version, migration strategy, and seed data initialization.

### BeeDatabase Class Structure

The core database class is defined at [lib/data/db.dart:194-504]() with:

- **Schema Version**: Currently at v14, tracked for migrations
- **Migration Strategy**: Handles incremental schema changes from v1 to v14
- **Seed Initialization**: `ensureSeed()` method for first-time data population
- **Connection Management**: `_openConnection()` using `LazyDatabase` with NativeDatabase backend

```mermaid
classDiagram
    class BeeDatabase {
        +int schemaVersion = 14
        +MigrationStrategy migration
        +ensureSeed(l10n, currency, useHierarchicalCategories)
    }
    
    class GeneratedBeeDatabase {
        <<generated>>
        +$LedgersTable ledgers
        +$AccountsTable accounts
        +$CategoriesTable categories
        +$TransactionsTable transactions
        +$RecurringTransactionsTable recurringTransactions
        +$ConversationsTable conversations
        +$MessagesTable messages
        +$TagsTable tags
        +$TransactionTagsTable transactionTags
        +$BudgetsTable budgets
        +$TransactionAttachmentsTable transactionAttachments
    }
    
    class LazyDatabase {
        +NativeDatabase createInBackground(file)
    }
    
    BeeDatabase --|> GeneratedBeeDatabase
    BeeDatabase --> LazyDatabase : uses
    GeneratedBeeDatabase --> Tables : contains
```

Sources: [lib/data/db.dart:194-526]()

### Table Definitions

Each table is defined using Drift's declarative syntax with typed columns:

**Example: Categories Table** ([lib/data/db.dart:37-52]()):
```dart
class Categories extends Table {
  IntColumn get id => integer().autoIncrement()();
  TextColumn get name => text()();
  TextColumn get kind => text()(); // expense / income
  TextColumn get icon => text().nullable()();
  IntColumn get sortOrder => integer().withDefault(const Constant(0))();
  IntColumn get parentId => integer().nullable()();
  IntColumn get level => integer().withDefault(const Constant(1))();
  TextColumn get iconType => text().withDefault(const Constant('material'))();
  TextColumn get customIconPath => text().nullable()();
  TextColumn get communityIconId => text().nullable()();
}
```

Drift generates strongly-typed data classes (`Category`, `CategoriesCompanion`) and table info classes automatically. The generated code is in [lib/data/db.g.dart:717-1216]().

Sources: [lib/data/db.dart:14-180](), [lib/data/db.g.dart:1-3000+]()

---

## Repository Pattern Architecture

BeeCount implements the **Repository Pattern** to abstract data access and enable runtime switching between local (Drift/SQLite) and cloud (Supabase) backends. All data operations flow through repository interfaces.

### BaseRepository Interface

The `BaseRepository` abstract class ([lib/data/repositories/base_repository.dart]()) defines the complete contract for data operations across all entities:

- **LedgerRepository**: Ledger CRUD, stats, transaction counting
- **TransactionRepository**: Transaction CRUD, watching, querying by date/category
- **CategoryRepository**: Category hierarchies, migration, transaction counts
- **AccountRepository**: Account management, balance calculations
- **StatisticsRepository**: Aggregations by category, day, month, year
- **RecurringTransactionRepository**: Recurring bill templates
- **AIRepository**: Conversation and message management
- **TagRepository**: Tag CRUD, transaction associations
- **BudgetRepository**: Budget limits and tracking
- **AttachmentRepository**: Transaction file attachments

**Repository Pattern Class Hierarchy**

```mermaid
classDiagram
    class BaseRepository {
        <<abstract>>
        +watchLedgers() Stream~List~Ledger~~
        +getAllLedgers() Future~List~Ledger~~
        +createLedger(name, currency) Future~int~
        +watchRecentTransactions(ledgerId, limit) Stream~List~Transaction~~
        +addTransaction(...) Future~int~
        +createCategory(name, kind) Future~int~
        +watchCategoriesWithCount() Stream~List~Record~~
        ...100+ methods
    }
    
    class LocalRepository {
        -BeeDatabase db
        -LocalLedgerRepository _ledgerRepo
        -LocalTransactionRepository _transactionRepo
        -LocalCategoryRepository _categoryRepo
        -LocalAccountRepository _accountRepo
        ...
        +delegates all methods to sub-repositories
    }
    
    class CloudRepository {
        -SupabaseProvider supabase
        -CloudLedgerRepository _ledger
        -CloudTransactionRepository _transaction
        -CloudCategoryRepository _category
        -CloudAccountRepository _account
        ...
        +delegates all methods to sub-repositories
    }
    
    class LocalCategoryRepository {
        -BeeDatabase db
        +createCategory(...) Future~int~
        +watchCategory(id) Stream~Category~
        +getTransactionCountByCategory(id) Future~int~
    }
    
    class CloudCategoryRepository {
        -SupabaseProvider supabase
        +createCategory(...) Future~int~
        +watchCategory(id) Stream~Category~
        +uses Realtime subscriptions
    }
    
    BaseRepository <|-- LocalRepository
    BaseRepository <|-- CloudRepository
    LocalRepository --> LocalCategoryRepository : delegates
    CloudRepository --> CloudCategoryRepository : delegates
    LocalCategoryRepository --> BeeDatabase : queries
    CloudCategoryRepository --> SupabaseProvider : queries
```

Sources: [lib/data/repositories/base_repository.dart](), [lib/data/repositories/local/local_repository.dart:18-46](), [lib/data/repositories/cloud/cloud_repository.dart:15-30]()

### Delegation Pattern

Both `LocalRepository` and `CloudRepository` use **delegation** to sub-repositories. Each domain entity has its own repository implementation:

**LocalRepository Delegation** ([lib/data/repositories/local/local_repository.dart:35-46]()):
```dart
LocalRepository(this.db) {
  _ledgerRepo = LocalLedgerRepository(db);
  _transactionRepo = LocalTransactionRepository(db);
  _categoryRepo = LocalCategoryRepository(db);
  _accountRepo = LocalAccountRepository(db);
  _statisticsRepo = LocalStatisticsRepository(db);
  _recurringTransactionRepo = LocalRecurringTransactionRepository(db);
  _aiRepo = LocalAIRepository(db);
  _tagRepo = LocalTagRepository(db);
  _budgetRepo = LocalBudgetRepository(db);
  _attachmentRepo = LocalAttachmentRepository(db);
}
```

All public methods delegate to the appropriate sub-repository. For example, category operations ([lib/data/repositories/local/local_repository.dart:335-361]()):
```dart
@override
Future<int> createCategory({required String name, required String kind, String? icon, int? sortOrder}) =>
    _categoryRepo.createCategory(name: name, kind: kind, icon: icon, sortOrder: sortOrder);

@override
Future<void> updateCategory(int id, {String? name, String? icon, int? parentId, int? level}) =>
    _categoryRepo.updateCategory(id, name: name, icon: icon, parentId: parentId, level: level);
```

Sources: [lib/data/repositories/local/local_repository.dart:1-1200+](), [lib/data/repositories/cloud/cloud_repository.dart:1-1200+]()

---

## Local vs Cloud Implementations

The repository implementations differ significantly in their data access strategies while maintaining interface compatibility.

### LocalRepository: Drift Queries

`LocalRepository` and its sub-repositories use **Drift query builders** for type-safe SQL operations:

**LocalCategoryRepository Example** ([lib/data/repositories/local/local_category_repository.dart:104-108]()):
```dart
Future<Category?> getCategoryById(int categoryId) async {
  return await (db.select(db.categories)
        ..where((c) => c.id.equals(categoryId)))
      .getSingleOrNull();
}
```

**Reactive Streams** are supported via Drift's `watch()` methods ([lib/data/repositories/local/local_category_repository.dart:449-453]()):
```dart
Stream<Category?> watchCategory(int categoryId) {
  return (db.select(db.categories)
    ..where((c) => c.id.equals(categoryId))
  ).watchSingleOrNull();
}
```

### CloudRepository: Supabase HTTP + Realtime

`CloudRepository` uses the `SupabaseProvider` from `flutter_cloud_sync_supabase` package to:

1. **Query via HTTP**: `databaseService.query()` with filters
2. **Subscribe to changes**: `realtimeService.channel()` with Postgres change callbacks
3. **Manual refresh**: Fetch data on realtime events

**CloudCategoryRepository Example** ([lib/data/repositories/cloud/cloud_category_repository.dart:174-185]()):
```dart
Future<Category?> getCategoryById(int categoryId) async {
  final results = await supabase.databaseService!.query(
    table: 'categories',
    filters: [
      QueryFilter(column: 'id', operator: 'eq', value: categoryId),
    ],
    limit: 1,
  );

  if (results.isEmpty) return null;
  return _categoryFromJson(results.first);
}
```

**Reactive Streams with Realtime** ([lib/data/repositories/cloud/cloud_category_repository.dart:443-480]()):
```dart
Stream<Category?> watchCategory(int categoryId) {
  final controller = StreamController<Category?>();

  // Initial fetch
  getCategoryById(categoryId).then((category) {
    if (!controller.isClosed) {
      controller.add(category);
    }
  });

  // Realtime subscription
  final channel = supabase.realtimeService!.channel('category:$categoryId');
  channel.onPostgresChanges(
    event: '*',
    schema: 'public',
    table: 'categories',
    callback: (payload) async {
      try {
        final category = await getCategoryById(categoryId);
        if (!controller.isClosed) {
          controller.add(category);
        }
      } catch (e) {
        if (!controller.isClosed) {
          controller.addError(e);
        }
      }
    },
  );

  channel.subscribe();
  controller.onCancel = () { channel.unsubscribe(); };
  return controller.stream;
}
```

### Data Flow Comparison

```mermaid
graph TB
    subgraph "Local Mode Data Flow"
        UI1["UI Components"]
        Provider1["Riverpod Providers"]
        LocalRepo["LocalRepository"]
        SubRepos["Sub-Repositories<br/>(LocalCategoryRepository, etc.)"]
        Drift["Drift ORM"]
        SQLite["SQLite Database<br/>beecount.sqlite"]
        
        UI1 -->|watch/read| Provider1
        Provider1 -->|call methods| LocalRepo
        LocalRepo -->|delegate| SubRepos
        SubRepos -->|query builders| Drift
        Drift -->|SQL| SQLite
        SQLite -.watch stream.-> Drift
        Drift -.reactive updates.-> SubRepos
        SubRepos -.return Stream.-> LocalRepo
        LocalRepo -.notify.-> Provider1
        Provider1 -.rebuild.-> UI1
    end
    
    subgraph "Cloud Mode Data Flow"
        UI2["UI Components"]
        Provider2["Riverpod Providers"]
        CloudRepo["CloudRepository"]
        SubReposCloud["Sub-Repositories<br/>(CloudCategoryRepository, etc.)"]
        SupabaseClient["SupabaseProvider"]
        PostgresDB["Supabase Postgres"]
        RealtimeChannel["Realtime Channels"]
        
        UI2 -->|watch/read| Provider2
        Provider2 -->|call methods| CloudRepo
        CloudRepo -->|delegate| SubReposCloud
        SubReposCloud -->|HTTP query| SupabaseClient
        SupabaseClient -->|REST API| PostgresDB
        PostgresDB -.Postgres Changes.-> RealtimeChannel
        RealtimeChannel -.broadcast.-> SubReposCloud
        SubReposCloud -.manual refresh + emit.-> CloudRepo
        CloudRepo -.notify.-> Provider2
        Provider2 -.rebuild.-> UI2
    end
```

Sources: [lib/data/repositories/local/local_category_repository.dart:1-661](), [lib/data/repositories/cloud/cloud_category_repository.dart:1-807]()

### Feature Parity and Limitations

| Feature | LocalRepository | CloudRepository |
|---------|----------------|-----------------|
| **CRUD Operations** | Full support via Drift | Full support via Supabase REST API |
| **Reactive Streams** | Native `watch()` support | Manual StreamController + Realtime |
| **Transactions** | Native DB transactions | Not supported (API limitation) |
| **Batch Operations** | `batch()` API | Loop through individual operations |
| **AI Features** | Supported | **Not supported** (local-only) |
| **Custom Icon Paths** | Supported | **Not supported** (file system) |
| **Complex Queries** | Custom SQL with Drift | Limited by REST API filters |

Cloud repository methods throw `UnimplementedError` for unsupported features ([lib/data/repositories/cloud/cloud_repository.dart:834-891]()):
```dart
@override
Future<Conversation?> getActiveConversation() async {
  throw UnimplementedError('AI 功能在云端模式下不可用');
}
```

Sources: [lib/data/repositories/local/local_repository.dart](), [lib/data/repositories/cloud/cloud_repository.dart:830-1200]()

---

## Data Models and Generated Code

Drift generates strongly-typed data classes and companion classes for each table.

### Generated Data Class Structure

For each table definition like `Categories`, Drift generates ([lib/data/db.g.dart:717-894]()):

1. **Table Info Class**: `$CategoriesTable` with column definitions
2. **Data Class**: `Category` (immutable data holder)
3. **Companion Class**: `CategoriesCompanion` (for inserts/updates with nullable fields)

**Category Data Class** ([lib/data/db.g.dart:896-1075]()):
```dart
class Category extends DataClass implements Insertable<Category> {
  final int id;
  final String name;
  final String kind;
  final String? icon;
  final int sortOrder;
  final int? parentId;
  final int level;
  final String iconType;
  final String? customIconPath;
  final String? communityIconId;
  
  // Serialization methods: toJson(), fromJson(), toColumns(), copyWith()
}
```

**CategoriesCompanion** for partial updates ([lib/data/db.g.dart:1077-1216]()):
```dart
class CategoriesCompanion extends UpdateCompanion<Category> {
  final Value<int> id;
  final Value<String> name;
  final Value<String> kind;
  // ... all fields wrapped in Value<T> (present/absent pattern)
}
```

### Type-Safe Queries

Drift's query builder provides compile-time type safety:

```dart
// Type-safe select with where clause
final categories = await (db.select(db.categories)
  ..where((c) => c.kind.equals('expense') & c.level.equals(1))
  ..orderBy([(c) => OrderingTerm(expression: c.sortOrder)])
).get(); // Returns List<Category>

// Type-safe joins
final query = db.select(db.transactions).join([
  leftOuterJoin(db.categories, db.categories.id.equalsExp(db.transactions.categoryId)),
]);
```

Sources: [lib/data/db.g.dart:1-3000+]()

---

## Migration System

BeeCount's database schema has evolved from **v1 to v14** through incremental migrations. Each migration adds fields, creates tables, or transforms data.

### Migration Strategy

The `MigrationStrategy` is defined in [lib/data/db.dart:201-471]() with an `onUpgrade` callback that handles version jumps:

```dart
@override
MigrationStrategy get migration => MigrationStrategy(
  onUpgrade: (migrator, from, to) async {
    if (from < 2) { /* v2 migration */ }
    if (from < 3) { /* v3 migration */ }
    // ... through v14
  },
);
```

### Schema Version History

| Version | Changes | Key Migration Logic |
|---------|---------|---------------------|
| **v2** | Add `sortOrder` to categories | `ALTER TABLE` + default value assignment |
| **v3** | Add `recurring_transactions` table | `createTable()` + add `recurring_id` to transactions |
| **v4** | Add `initial_balance` to accounts | `ALTER TABLE` with default 0.0 |
| **v5** | Account independence (currency per account) | Add `currency`, `created_at`, `updated_at` columns |
| **v6** | Hierarchical categories | Add `parent_id` and `level` columns |
| **v7** | Recurring transactions support transfers | Rebuild table with nullable `category_id`, add `to_account_id` |
| **v8** | AI chat feature | Create `conversations` and `messages` tables |
| **v9** | Shared ledgers | Add `type` column to ledgers (personal/shared) |
| **v10** | Tags feature | Create `tags` and `transaction_tags` tables with indexes |
| **v11** | Budgets | Create `budgets` table with indexes |
| **v12** | Transaction attachments | Create `transaction_attachments` table with indexes |
| **v13** | Custom category icons | Add `icon_type`, `custom_icon_path`, `community_icon_id` |
| **v14** | Virtual transfer category | Migrate transfer transactions to use virtual category |

**Migration Version Timeline**

```mermaid
timeline
    title Database Schema Evolution
    v1-v2 : Category sorting
         : Add sortOrder field
    v3-v4 : Recurring bills
         : RecurringTransactions table
         : Account initial balance
    v5-v6 : Account independence
         : Currency per account
         : Hierarchical categories
    v7-v8 : Transfer support
         : AI chat tables
         : Conversations and Messages
    v9-v10 : Shared ledgers
          : Tags system
          : Many-to-many tagging
    v11-v12 : Budgets
           : Transaction attachments
           : File management
    v13-v14 : Custom icons
           : Icon types
           : Virtual transfer category
```

Sources: [lib/data/db.dart:201-471]()

### Complex Migration Example: v7

Version 7 required **rebuilding the `recurring_transactions` table** because SQLite doesn't support modifying column constraints ([lib/data/db.dart:291-345]()):

```dart
if (from < 7) {
  print('[DB Migration] 开始迁移到 v7: 周期账单支持转账');
  
  // 1. Create new table with updated schema
  await customStatement('''
    CREATE TABLE IF NOT EXISTS recurring_transactions_new (
      id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
      category_id INTEGER,  -- Now nullable
      to_account_id INTEGER, -- New field for transfers
      -- ... other fields
    );
  ''');

  // 2. Copy data from old table
  await customStatement('''
    INSERT INTO recurring_transactions_new
    SELECT id, ledger_id, type, amount, category_id, account_id,
           NULL as to_account_id, ...
    FROM recurring_transactions;
  ''');

  // 3. Drop old table
  await customStatement('DROP TABLE recurring_transactions;');

  // 4. Rename new table
  await customStatement('ALTER TABLE recurring_transactions_new RENAME TO recurring_transactions;');
}
```

This pattern avoids destructive schema changes while preserving user data.

Sources: [lib/data/db.dart:291-345]()

### Data Transformation Migration: v14

Version 14 migrates existing transfer transactions to use a virtual "转账" (Transfer) category ([lib/data/db.dart:463-469]()):

```dart
if (from < 14) {
  print('[DB Migration] 开始迁移到 v14: 迁移转账记录到虚拟转账分类');
  await SeedService.migrateTransferTransactions(this);
  logger.info('DB', 'v14 迁移完成: 转账记录已关联到虚拟转账分类');
}
```

The `SeedService.migrateTransferTransactions()` method handles the data transformation logic.

Sources: [lib/data/db.dart:463-469]()

---

## Seed Data Initialization

The `ensureSeed()` method initializes default data for new installations ([lib/data/db.dart:479-503]()):

```dart
Future<void> ensureSeed({
  AppLocalizations? l10n,
  String currency = 'CNY',
  bool useHierarchicalCategories = false,
  bool skipCategories = false,
}) async {
  logger.info('db', 'ensureSeed 被调用');
  
  // If no l10n provided, use default English
  final effectiveL10n = l10n ?? lookupAppLocalizations(const Locale('en'));
  
  await SeedService.seedDatabase(
    this,
    effectiveL10n,
    currency: currency,
    useHierarchicalCategories: useHierarchicalCategories,
    skipCategories: skipCategories,
  );
  logger.info('db', '数据库初始化完成');
}
```

The `SeedService` creates:
- Default ledger with localized name
- Default accounts (cash, bank card)
- Expense and income categories with localized names
- Virtual transfer category (kind='transfer')

The seed process is **localization-aware**, creating category names in the user's selected language.

Sources: [lib/data/db.dart:479-503](), [lib/services/data/seed_service.dart]()

---

## Repository Method Patterns

### Imperative Operations (Future-based)

Most CRUD operations return `Future<T>`:

```dart
// Create
Future<int> createCategory({required String name, required String kind});

// Read
Future<Category?> getCategoryById(int categoryId);
Future<List<Category>> getTopLevelCategories(String kind);

// Update
Future<void> updateCategory(int id, {String? name, String? icon});

// Delete
Future<void> deleteCategory(int id);
```

### Reactive Operations (Stream-based)

Watch operations return `Stream<T>` for real-time updates:

```dart
// Watch single entity
Stream<Category?> watchCategory(int categoryId);

// Watch collections
Stream<List<Category>> watchCategoryWithSubs(int categoryId);
Stream<List<({Category category, int transactionCount})>> watchCategoriesWithCount();
```

Riverpod providers consume these streams to automatically rebuild UI when data changes.

### Batch Operations

Both repositories support batch operations, though implementations differ:

**Local (Drift batches)** ([lib/data/repositories/local/local_category_repository.dart:580-584]()):
```dart
Future<void> batchInsertCategories(List<CategoriesCompanion> categories) async {
  await db.batch((batch) {
    batch.insertAll(db.categories, categories);
  });
}
```

**Cloud (loop through API)** ([lib/data/repositories/cloud/cloud_category_repository.dart:747-749]()):
```dart
Future<void> batchInsertCategories(List<CategoriesCompanion> categories) async {
  throw UnimplementedError('云端批量插入分类暂不支持');
}
```

Sources: [lib/data/repositories/category_repository.dart:1-158](), [lib/data/repositories/local/local_category_repository.dart](), [lib/data/repositories/cloud/cloud_category_repository.dart]()

---

## Summary

The Data Layer provides a robust, dual-mode persistence system:

- **Database Schema**: 14 tables at version v14 with incremental migrations
- **ORM**: Drift provides type-safe queries and generated code for local mode
- **Repository Pattern**: Unified interface (`BaseRepository`) with local and cloud implementations
- **Delegation**: Sub-repositories handle domain-specific operations
- **Reactive Streams**: Both modes support `watch()` for real-time UI updates
- **Migration System**: Handles schema evolution from v1 to v14 without data loss
- **Seed Data**: Localized initialization for first-time users

This architecture enables BeeCount to operate fully offline with local SQLite while offering optional cloud sync via Supabase, all behind a single consistent API.

---

