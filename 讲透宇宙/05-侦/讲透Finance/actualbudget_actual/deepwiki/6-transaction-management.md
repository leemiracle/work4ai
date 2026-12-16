<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 6 Transaction Management · fetched 2026-11-12 -->

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/desktop-client/src/components/accounts/Account.tsx](packages/desktop-client/src/components/accounts/Account.tsx)
- [packages/desktop-client/src/components/accounts/Header.tsx](packages/desktop-client/src/components/accounts/Header.tsx)
- [packages/desktop-client/src/components/formula/QueryManager.tsx](packages/desktop-client/src/components/formula/QueryManager.tsx)
- [packages/desktop-client/src/components/rules/ActionExpression.tsx](packages/desktop-client/src/components/rules/ActionExpression.tsx)
- [packages/desktop-client/src/components/rules/ConditionExpression.tsx](packages/desktop-client/src/components/rules/ConditionExpression.tsx)
- [packages/desktop-client/src/components/rules/RuleEditor.tsx](packages/desktop-client/src/components/rules/RuleEditor.tsx)
- [packages/desktop-client/src/components/rules/RuleRow.tsx](packages/desktop-client/src/components/rules/RuleRow.tsx)
- [packages/desktop-client/src/components/rules/Value.tsx](packages/desktop-client/src/components/rules/Value.tsx)
- [packages/desktop-client/src/components/transactions/TransactionList.tsx](packages/desktop-client/src/components/transactions/TransactionList.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.test.tsx)
- [packages/desktop-client/src/components/transactions/TransactionsTable.tsx](packages/desktop-client/src/components/transactions/TransactionsTable.tsx)
- [packages/desktop-client/src/hooks/useDisplayPayee.tsx](packages/desktop-client/src/hooks/useDisplayPayee.tsx)
- [packages/desktop-client/src/hooks/useFormulaExecution.test.ts](packages/desktop-client/src/hooks/useFormulaExecution.test.ts)
- [packages/desktop-client/src/hooks/useFormulaExecution.ts](packages/desktop-client/src/hooks/useFormulaExecution.ts)
- [packages/loot-core/src/mocks/budget.ts](packages/loot-core/src/mocks/budget.ts)
- [packages/loot-core/src/mocks/index.ts](packages/loot-core/src/mocks/index.ts)
- [packages/loot-core/src/server/rules/action.ts](packages/loot-core/src/server/rules/action.ts)
- [packages/loot-core/src/server/rules/app.ts](packages/loot-core/src/server/rules/app.ts)
- [packages/loot-core/src/server/rules/formula-action.test.ts](packages/loot-core/src/server/rules/formula-action.test.ts)
- [packages/loot-core/src/server/rules/index.test.ts](packages/loot-core/src/server/rules/index.test.ts)
- [packages/loot-core/src/server/rules/rule.ts](packages/loot-core/src/server/rules/rule.ts)
- [packages/loot-core/src/server/transactions/transaction-rules.test.ts](packages/loot-core/src/server/transactions/transaction-rules.test.ts)
- [packages/loot-core/src/server/transactions/transaction-rules.ts](packages/loot-core/src/server/transactions/transaction-rules.ts)
- [packages/loot-core/src/shared/rules.test.ts](packages/loot-core/src/shared/rules.test.ts)
- [packages/loot-core/src/shared/rules.ts](packages/loot-core/src/shared/rules.ts)
- [packages/loot-core/src/shared/transactions.test.ts](packages/loot-core/src/shared/transactions.test.ts)
- [packages/loot-core/src/shared/transactions.ts](packages/loot-core/src/shared/transactions.ts)
- [packages/loot-core/src/types/models/rule.ts](packages/loot-core/src/types/models/rule.ts)
- [upcoming-release-notes/fix-schedule-preview-split-payee.md](upcoming-release-notes/fix-schedule-preview-split-payee.md)
- [upcoming-release-notes/show-group-column.md](upcoming-release-notes/show-group-column.md)

</details>



This document provides a high-level overview of the transaction management system in Actual Budget, focusing on how transaction data is edited, automated via rules, synchronized with banks, and reconciled. Transactions flow through a multi-stage pipeline: input/import → normalization → rule processing → matching/reconciliation → persistence.

## Transaction Data Flow

Transactions in Actual Budget move through a processing pipeline that ensures data integrity and consistency across the local-first architecture.

**Transaction Processing Pipeline**

```mermaid
flowchart TD
    subgraph "Input Layer"
        Manual["Manual Entry
        TransactionsTable.tsx"]
        Sync["Bank Sync
        syncAccount()"]
        Import["File Import
        OFX/CSV/QFX"]
    end
    
    subgraph "Logic Layer"
        Normalize["Normalization
        normalizeTransactions()"]
        Rules["Rule Engine
        runRules()"]
        Match["Matching Algorithm
        matchTransactions()"]
        Reconcile["Reconciliation
        reconcileTransactions()"]
    end
    
    subgraph "Persistence Layer"
        Batch["Batch Update
        batchUpdateTransactions()"]
        SQLite["SQLite DB
        db.insertTransaction()"]
        CRDT["CRDT Sync
        withMutation()"]
    end
    
    Manual --> Normalize
    Sync --> Normalize
    Import --> Normalize
    
    Normalize --> Rules
    Rules --> Match
    Match --> Reconcile
    
    Reconcile --> Batch
    Batch --> SQLite
    SQLite --> CRDT
```

Sources: [packages/desktop-client/src/components/transactions/TransactionList.tsx:67-88](), [packages/loot-core/src/server/transactions/transaction-rules.ts:224-234]()

## Transaction UI & Editing

The primary interface for managing transactions is a virtualized table that supports inline editing, keyboard navigation, and bulk operations. The system uses "optimistic updates," where the UI reflects changes immediately while the background worker processes the persistence.

*   **Inline Editing**: Handled via specialized cell components like `InputCell`, `CategoryAutocomplete`, and `PayeeAutocomplete` [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:91-103]().
*   **Split Transactions**: Managed via a parent-child relationship where the sum of child amounts must equal the parent amount. Sub-transactions are assigned distinct descending `sort_order` values [packages/loot-core/src/shared/transactions.ts:61-68](), [packages/loot-core/src/shared/transactions.ts:97-111]().
*   **Batch Operations**: Supports bulk editing, duplicating, and deleting transactions via the `SelectedTransactionsButton` and associated batch handlers [packages/desktop-client/src/components/accounts/Header.tsx:99-121]().

For details, see [Transaction UI & Editing](#6.1).

## Transaction Rules & Automation

Actual Budget features a powerful rules engine that automates categorization and cleanup. Rules consist of conditions (IF) and actions (THEN).

**Rule Entity Structure**

| Entity | Code Identifier | Role |
| --- | --- | --- |
| **Condition** | `RuleConditionEntity` | Defines matching criteria (e.g., `payee is 'Amazon'`) |
| **Action** | `RuleActionEntity` | Defines transformations (e.g., `set category to 'Shopping'`) |
| **Stage** | `rule.stage` | Determines if rule runs before (`pre`) or after (`post`) processing |

Rules are ranked and applied in a specific order to ensure predictable outcomes. The system supports advanced features like Handlebars templates for notes and formula-based actions for complex amount calculations [packages/loot-core/src/server/rules/action.ts:59-69](), [packages/loot-core/src/server/rules/action.ts:94-118]().

For details, see [Transaction Rules & Automation](#6.2).

## Bank Synchronization & Import

Transactions can be fetched automatically via third-party aggregators or imported manually from files.

*   **Aggregators**: Support for GoCardless, SimpleFin, Pluggy, Akahu, and Enable Banking integrations.
*   **Normalization**: Raw data from various sources is converted into a standard `TransactionEntity` format. The system allows users to "learn" categories based on payee history during the import process [packages/desktop-client/src/components/transactions/TransactionList.tsx:67-77]().

For details, see [Bank Synchronization & Import](#6.3).

## Transaction Reconciliation & Matching

To prevent duplicates during import, the system employs a multi-pass matching algorithm and a reconciliation workflow to ensure the local ledger matches the bank balance.

**Matching Logic Space**

```mermaid
graph TD
    subgraph "Code Entity Space"
        RECON["reconciliation.ts"]
        MATCH["matchTransactions()"]
        UPDATE["updateTransaction()"]
        DIFF["diffItems()"]
    end

    subgraph "Natural Language Space"
        Dups["Prevent Duplicates"]
        Sync["Sync Balances"]
        Recon["Reconcile Statement"]
    end

    Dups --- MATCH
    Sync --- RECON
    Recon --- RECON
    MATCH --- UPDATE
    UPDATE --- DIFF
```

The system calculates running balances and provides a specific "Reconciling" mode to resolve differences between the current budget balance and the actual bank balance [packages/desktop-client/src/components/accounts/Account.tsx:147-169](), [packages/desktop-client/src/components/accounts/Header.tsx:56-56]().

For details, see [Transaction Reconciliation & Matching](#6.4).

## Payee Management

Payees are central to transaction organization. The system manages unique payee records, handles transfer relationships between accounts, and learns category preferences over time.

*   **Transfer Accounts**: Special payees that represent movement between accounts. Linking a transaction to a transfer payee automatically creates the corresponding transaction in the destination account [packages/desktop-client/src/components/transactions/TransactionList.tsx:87-110]().
*   **Rules Integration**: Payees are often the primary trigger for transaction rules, with an indexer optimized for matching `imported_payee` strings [packages/loot-core/src/server/transactions/transaction-rules.ts:62-72]().

For details, see [Payee Management](#6.5).

Sources: [packages/loot-core/src/shared/transactions.ts:8-68](), [packages/loot-core/src/server/rules/action.ts:37-89](), [packages/desktop-client/src/components/transactions/TransactionsTable.tsx:53-69](), [packages/loot-core/src/server/transactions/transaction-rules.ts:123-168]()

---

