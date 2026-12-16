<!-- source: DeepWiki mcp.deepwiki.com · repo frappe/erpnext · page 7 Financial Accounting · fetched 2026-11-17 -->

# Financial Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [erpnext/accounts/doctype/gl_entry/gl_entry.json](erpnext/accounts/doctype/gl_entry/gl_entry.json)
- [erpnext/accounts/doctype/gl_entry/gl_entry.py](erpnext/accounts/doctype/gl_entry/gl_entry.py)
- [erpnext/accounts/doctype/journal_entry/journal_entry.js](erpnext/accounts/doctype/journal_entry/journal_entry.js)
- [erpnext/accounts/doctype/journal_entry/journal_entry.json](erpnext/accounts/doctype/journal_entry/journal_entry.json)
- [erpnext/accounts/doctype/journal_entry/journal_entry.py](erpnext/accounts/doctype/journal_entry/journal_entry.py)
- [erpnext/accounts/doctype/journal_entry/test_journal_entry.py](erpnext/accounts/doctype/journal_entry/test_journal_entry.py)
- [erpnext/accounts/doctype/journal_entry_account/journal_entry_account.json](erpnext/accounts/doctype/journal_entry_account/journal_entry_account.json)
- [erpnext/accounts/doctype/payment_entry/payment_entry.js](erpnext/accounts/doctype/payment_entry/payment_entry.js)
- [erpnext/accounts/doctype/payment_entry/payment_entry.json](erpnext/accounts/doctype/payment_entry/payment_entry.json)
- [erpnext/accounts/doctype/payment_entry/payment_entry.py](erpnext/accounts/doctype/payment_entry/payment_entry.py)
- [erpnext/accounts/doctype/payment_entry/test_payment_entry.py](erpnext/accounts/doctype/payment_entry/test_payment_entry.py)
- [erpnext/accounts/doctype/tax_rule/tax_rule.js](erpnext/accounts/doctype/tax_rule/tax_rule.js)
- [erpnext/accounts/doctype/tax_rule/tax_rule.json](erpnext/accounts/doctype/tax_rule/tax_rule.json)
- [erpnext/accounts/doctype/tax_rule/tax_rule.py](erpnext/accounts/doctype/tax_rule/tax_rule.py)
- [erpnext/accounts/doctype/tax_rule/test_tax_rule.py](erpnext/accounts/doctype/tax_rule/test_tax_rule.py)
- [erpnext/accounts/general_ledger.py](erpnext/accounts/general_ledger.py)
- [erpnext/accounts/party.py](erpnext/accounts/party.py)
- [erpnext/accounts/utils.py](erpnext/accounts/utils.py)
- [erpnext/public/js/utils/party.js](erpnext/public/js/utils/party.js)

</details>



## Purpose and Scope

ERPNext’s financial accounting area connects transaction documents, payments, and journal vouchers to ledger posting and financial management. This parent page maps the main accounting workflows to their code entities and links to child pages for implementation details. The visible code shows `PaymentEntry` and `JournalEntry` extending `AccountsController`, and `make_gl_entries` processing ledger maps and creating payment-ledger entries. [erpnext/accounts/doctype/payment_entry/payment_entry.py:53-65]()[erpnext/accounts/doctype/journal_entry/journal_entry.py:40-54]()[erpnext/accounts/general_ledger.py:34-75]()

**Sources:** [erpnext/accounts/doctype/payment_entry/payment_entry.py:53-65](), [erpnext/accounts/doctype/journal_entry/journal_entry.py:40-54](), [erpnext/accounts/general_ledger.py:34-75]()

## Accounting Flow at a Glance

The accounting flow brings together transaction vouchers and their shared ledger pipeline. `make_gl_entries` validates and processes a GL map, then saves entries; on non-cancelled postings, it can also create payment-ledger entries. The `GLEntry` DocType represents account, debit/credit, voucher, party, cost center, and currency dimensions. [erpnext/accounts/general_ledger.py:34-75]()[erpnext/accounts/doctype/gl_entry/gl_entry.py:29-73]()

**Diagram: Voucher-to-ledger code map**

```mermaid
flowchart LR
    PaymentEntry["PaymentEntry"]
    JournalEntry["JournalEntry"]
    GLMap["gl_map"]
    MakeGL["make_gl_entries"]
    ProcessGL["process_gl_map"]
    PLE["create_payment_ledger_entry"]
    Save["save_entries"]
    GLE["GLEntry"]

    PaymentEntry --> GLMap
    JournalEntry --> GLMap
    GLMap --> MakeGL
    MakeGL --> ProcessGL
    MakeGL --> PLE
    MakeGL --> Save
    Save --> GLE
```

**Sources:** [erpnext/accounts/doctype/payment_entry/payment_entry.py:35-39](), [erpnext/accounts/doctype/journal_entry/journal_entry.py:33-40](), [erpnext/accounts/general_ledger.py:34-75](), [erpnext/accounts/general_ledger.py:141-153](), [erpnext/accounts/doctype/gl_entry/gl_entry.py:29-73]()

## Ledger Posting and Dimensions

`make_gl_entries` applies budget validation, accounting-period and disabled-account checks, processes the GL map, and then persists entries. Before merging entries and normalizing debit/credit signs, `process_gl_map` distributes entries according to cost-center allocation where applicable. `GLEntry.validate` handles fiscal-year and cost-center checks and sets reporting-currency amounts. [erpnext/accounts/general_ledger.py:34-75]()[erpnext/accounts/general_ledger.py:141-196]()[erpnext/accounts/doctype/gl_entry/gl_entry.py:84-96]()

For the GL Entry structure, posting pipeline, and cost center allocation, see [General Ledger System](#7.1).

**Sources:** [erpnext/accounts/general_ledger.py:34-75](), [erpnext/accounts/general_ledger.py:141-196](), [erpnext/accounts/doctype/gl_entry/gl_entry.py:84-96]()

## Payments and Journal Vouchers

`PaymentEntry` models receipts, payments, and internal transfers. Its validation sequence sets party-account context and missing values, checks payment and reference details, calculates amounts, and applies taxes. Its `references` table connects payment records to reference documents. [erpnext/accounts/doctype/payment_entry/payment_entry.py:65-65]()[erpnext/accounts/doctype/payment_entry/payment_entry.py:174-192]()[erpnext/accounts/doctype/payment_entry/payment_entry.json:11-64]()

`JournalEntry` is a double-entry voucher used for manual and system-generated postings. Its voucher types include opening, inter-company, depreciation, exchange gain/loss, deferred revenue, and deferred expense entries; validation checks account rows, parties, currencies, and debit/credit amounts. [erpnext/accounts/doctype/journal_entry/journal_entry.py:48-55]()[erpnext/accounts/doctype/journal_entry/journal_entry.py:114-133]()[erpnext/accounts/doctype/journal_entry/journal_entry.py:141-185]()

For payment lifecycle and allocations, see [Payment Entry](#7.2). For journal voucher types and related workflows, see [Journal Entry](#7.3).

**Sources:** [erpnext/accounts/doctype/payment_entry/payment_entry.py:65-65](), [erpnext/accounts/doctype/payment_entry/payment_entry.py:174-192](), [erpnext/accounts/doctype/payment_entry/payment_entry.json:11-64](), [erpnext/accounts/doctype/journal_entry/journal_entry.py:48-55](), [erpnext/accounts/doctype/journal_entry/journal_entry.py:114-133](), [erpnext/accounts/doctype/journal_entry/journal_entry.py:141-185]()

## Outstanding Balances, Reconciliation, and Reporting

The accounting code connects GL posting with payment-ledger creation and outstanding tracking. `GLEntry.on_update` includes an outstanding-amount update path for referenced vouchers under specified conditions, while `accounts.utils` defines the outstanding-tracking document types. [erpnext/accounts/general_ledger.py:55-65]()[erpnext/accounts/doctype/gl_entry/gl_entry.py:113-131]()[erpnext/accounts/utils.py:61-62]()

Fiscal-year utilities provide date- and company-aware fiscal-year selection and validation. The child pages cover reporting, reconciliation, currency, banking, budgeting, period closing, and deferred accounting; consult those pages for their respective workflows. [erpnext/accounts/utils.py:65-96]()[erpnext/accounts/utils.py:99-144]()

For details, see [Payment Ledger and Outstanding Tracking](#7.4), [Payment Reconciliation](#7.5), [Financial Reporting](#7.6), [Multi-Currency Accounting](#7.7), [Banking and Reconciliation](#7.8), [Budgeting and Period Closing](#7.9), and [Deferred Revenue and Subscriptions](#7.10).

**Sources:** [erpnext/accounts/general_ledger.py:55-65](), [erpnext/accounts/doctype/gl_entry/gl_entry.py:113-131](), [erpnext/accounts/utils.py:61-62](), [erpnext/accounts/utils.py:65-96](), [erpnext/accounts/utils.py:99-144]()

## Natural-Language Concepts to Code Entities

This map associates accounting concepts with code identifiers used in the accounting flow. `make_gl_entries` invokes `process_gl_map`; the processing path can call `create_payment_ledger_entry` before `save_entries`. [erpnext/accounts/general_ledger.py:34-75]()[erpnext/accounts/general_ledger.py:141-153]()

**Diagram: Accounting concepts and implementation entities**

```mermaid
flowchart LR
    Receipt["Receipt or payment"]
    Voucher["PaymentEntry"]
    Journal["Manual or system journal"]
    JE["JournalEntry"]
    Posting["Ledger posting"]
    MakeGL["make_gl_entries"]
    Map["process_gl_map"]
    Record["GLEntry"]
    Outstanding["Payment ledger creation"]
    CreatePLE["create_payment_ledger_entry"]

    Receipt --> Voucher
    Journal --> JE
    Voucher --> MakeGL
    JE --> MakeGL
    MakeGL --> Map
    Map --> Record
    MakeGL --> CreatePLE
    CreatePLE --> Outstanding
```

**Sources:** [erpnext/accounts/doctype/payment_entry/payment_entry.py:65-65](), [erpnext/accounts/doctype/journal_entry/journal_entry.py:48-55](), [erpnext/accounts/general_ledger.py:34-75](), [erpnext/accounts/general_ledger.py:141-153]()

## Child Pages

The following pages expand the accounting topics introduced here:

| Page | Focus |
|---|---|
| [General Ledger System](#7.1) | GL Entry structure, `make_gl_entries` processing, and cost center allocation. |
| [Payment Entry](#7.2) | Payment lifecycle, validation, references, payment requests/orders, and payment terms. |
| [Journal Entry](#7.3) | Journal Entry types, inter-company vouchers, stock entries, and depreciation journals. |
| [Payment Ledger and Outstanding Tracking](#7.4) | Payment Ledger Entry creation, advances, outstanding calculations, dunning, and invoice-payment linking. |
| [Payment Reconciliation](#7.5) | Reconciliation, unreconciliation, matching, and exchange gain/loss handling. |
| [Financial Reporting](#7.6) | Receivable/payable and ledger reports, trial balance, financial statements, templates, and ratios. |
| [Multi-Currency Accounting](#7.7) | Exchange rates, currency conversion, revaluation, and exchange gain/loss journalization. |
| [Banking and Reconciliation](#7.8) | Bank transaction import, reconciliation tools, party matching, and bank clearance workflows. |
| [Budgeting and Period Closing](#7.9) | Budgets, variance tracking, period closing, opening invoices, and fiscal years. |
| [Deferred Revenue and Subscriptions](#7.10) | Deferred recognition, subscription billing automation, and invoice discounting. |

**Sources:** [erpnext/accounts/general_ledger.py:34-75](), [erpnext/accounts/doctype/payment_entry/payment_entry.py:174-192](), [erpnext/accounts/doctype/journal_entry/journal_entry.py:114-133](), [erpnext/accounts/utils.py:61-62](), [erpnext/accounts/utils.py:65-96]()

---

